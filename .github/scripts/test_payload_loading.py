#!/usr/bin/env python3
"""Exercise browser payload staging and sending without executing an ELF."""

from pathlib import Path
import subprocess
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
SITE_ROOT = REPO_ROOT / "document/en/ps5"

NODE_HARNESS = r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const site = process.argv[1];
const scenario = process.argv[2];
const source = fs.readFileSync(path.join(site, 'main.js'), 'utf8').replace(/\r/g, '');

function section(startMarker, endMarker, includeEnd = false) {
    const start = source.indexOf(startMarker);
    const end = source.indexOf(endMarker, start);
    assert(start >= 0 && end > start, 'Real main.js helper boundaries must exist');
    return source.slice(start, end + (includeEnd ? endMarker.length : 0));
}

const allocations = [];
let nextAddress = 0x100000000;
let failAllocation = false;
let allocationAttempts = 0;
let responseBytes = new Uint8Array();
let responseOK = true;
let expectedSend = null;
let sentBytes = 0;
let writeCount = 0;
let closeCount = 0;
let connectedPort = null;
const context = vm.createContext({
    window: {},
    LogLevel: { LOG: 0 },
    log: async () => {},
    fetch: async () => ({
        ok: responseOK,
        status: responseOK ? 200 : 503,
        arrayBuffer: async () => responseBytes.buffer.slice(
            responseBytes.byteOffset, responseBytes.byteOffset + responseBytes.byteLength),
    }),
    SYS_SOCKET: 1, SYS_CONNECT: 2, SYS_WRITE: 3, SYS_CLOSE: 4,
    AF_INET: 2, SOCK_STREAM: 1,
    htons: port => port,
    build_addr: (_p, _store, _family, port) => { connectedPort = port; },
});
vm.runInContext(fs.readFileSync(path.join(site, 'int64.js'), 'utf8'), context);
const addressOf = pointer => pointer.hi * 0x100000000 + pointer.low;
context.p = {
    malloc(size, type) {
        allocationAttempts++;
        if (failAllocation) throw new RangeError('simulated allocation failure');
        assert.equal(type, 1, 'Staging and socket memory must use byte arrays');
        const pointer = new context.int64(nextAddress % 0x100000000,
                                          Math.floor(nextAddress / 0x100000000));
        pointer.backing = new Uint8Array(size + 1000); // real malloc(type=1) padding
        allocations.push({ address: nextAddress, backing: pointer.backing });
        nextAddress += 0x10000000;
        return pointer;
    },
};
context.chain = {
    async syscall(number, socket, pointer, requested) {
        if (number === context.SYS_SOCKET) return new context.int64(7, 0);
        assert.equal(socket, 7);
        if (number === context.SYS_CONNECT) return new context.int64(0, 0);
        if (number === context.SYS_CLOSE) {
            closeCount++;
            return new context.int64(0, 0);
        }
        assert.equal(number, context.SYS_WRITE);
        assert(expectedSend, 'No native write before a send is requested');
        assert.equal(requested, expectedSend.byteLength - sentBytes);
        const address = addressOf(pointer);
        const allocation = allocations.find(entry => address >= entry.address &&
            address < entry.address + entry.backing.byteLength);
        assert(allocation, 'Native pointer must refer to a registered allocation');
        const offset = address - allocation.address;
        assert.equal(offset, sentBytes, 'Partial writes must advance the native pointer');
        const written = Math.min(requested, 1000003);
        // Read native memory by pointer address, not int64.backing's JS view.
        const actual = Buffer.from(allocation.backing.buffer, offset, written);
        const expected = Buffer.from(expectedSend.buffer,
                                     expectedSend.byteOffset + sentBytes, written);
        assert.equal(Buffer.compare(actual, expected), 0, 'Sent bytes must match the file');
        sentBytes += written;
        writeCount++;
        return new context.int64(written, 0);
    },
};
vm.runInContext(section('var load_payload_into_elf_store_from_local_file = async function',
                        '    if (!wkOnly) {'), context);
vm.runInContext(section('async function send_buffer_to_port(buffer, size, port)',
                        'send_buffer_to_port.sock_addr_store = p.malloc(0x10, 1);', true), context);

function synthetic(length) {
    const bytes = new Uint8Array(length);
    for (let i = 0; i < length; i++) bytes[i] = (i * 31 + (i >>> 16)) & 255;
    return bytes;
}

async function stage(bytes) {
    responseBytes = bytes;
    const length = await context.load_payload_into_elf_store_from_local_file('payloads/test.elf');
    assert.equal(length, bytes.byteLength);
    const staged = Buffer.from(context.elf_store.backing.buffer, 0, length);
    assert.equal(Buffer.compare(staged, Buffer.from(bytes)), 0);
    assert(context.elf_store_size >= length);
    return length;
}

async function send(bytes, length) {
    expectedSend = bytes;
    sentBytes = writeCount = closeCount = 0;
    await context.send_buffer_to_port(context.elf_store, length, 9021);
    assert.equal(sentBytes, bytes.byteLength);
    assert.equal(connectedPort, 9021);
    assert.equal(closeCount, 1);
    assert.equal(writeCount, Math.ceil(length / 1000003));
}

async function main() {
    if (scenario === 'mvfg') {
        const metadata = JSON.parse(fs.readFileSync(
            path.join(site, 'payloads/ps5-mvfg/metadata.json'), 'utf8'));
        const version = metadata.versions.find(version => version.isDefault);
        const bytes = fs.readFileSync(path.join(site, version.filePath));
        await send(bytes, await stage(bytes));
    } else if (scenario === 'large_then_small') {
        const large = synthetic(42 * 1024 * 1024 + 7);
        await send(large, await stage(large));
        const pointer = context.elf_store;
        const capacity = context.elf_store_size;
        const attempts = allocationAttempts;
        const small = synthetic(7919);
        await send(small, await stage(small));
        assert.equal(context.elf_store, pointer, 'A smaller payload must reuse staging memory');
        assert.equal(context.elf_store_size, capacity);
        assert.equal(allocationAttempts, attempts);
    } else if (scenario === 'fetch_failure') {
        const original = synthetic(3073);
        await stage(original);
        const pointer = context.elf_store;
        const capacity = context.elf_store_size;
        const attempts = allocationAttempts;
        responseOK = false;
        await assert.rejects(stage(synthetic(5000)), /Status: 503/);
        assert.equal(context.elf_store, pointer);
        assert.equal(context.elf_store_size, capacity);
        assert.equal(allocationAttempts, attempts);
        await send(original, original.byteLength);
        responseOK = true;
        const recovery = synthetic(8011);
        await send(recovery, await stage(recovery));
    } else if (scenario === 'allocation_failure') {
        const original = synthetic(4099);
        await stage(original);
        const pointer = context.elf_store;
        const capacity = context.elf_store_size;
        failAllocation = true;
        const large = synthetic(23 * 1024 * 1024 + 11);
        await assert.rejects(stage(large), /simulated allocation failure/);
        assert.equal(context.elf_store, pointer, 'Failed growth must preserve the native pointer');
        assert.equal(context.elf_store_size, capacity, 'Failed growth must preserve capacity');
        await send(original, original.byteLength);
        failAllocation = false;
        await send(large, await stage(large));
    } else {
        throw new Error('Unknown scenario: ' + scenario);
    }
}
main().catch(error => { console.error(error.stack); process.exitCode = 1; });
"""


class PayloadLoadingTests(unittest.TestCase):
    def run_scenario(self, scenario):
        result = subprocess.run(
            ["node", "-e", NODE_HARNESS, str(SITE_ROOT), scenario],
            capture_output=True, text=True, cwd=REPO_ROOT, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_actual_mvfg_stages_and_sends_all_bytes_after_partial_writes(self):
        self.run_scenario("mvfg")

    def test_over_32_mib_grows_then_smaller_payload_reuses_only_its_bytes(self):
        self.run_scenario("large_then_small")

    def test_fetch_failure_preserves_previous_payload_and_recovers(self):
        self.run_scenario("fetch_failure")

    def test_allocation_failure_preserves_pointer_and_capacity_then_recovers(self):
        self.run_scenario("allocation_failure")


if __name__ == "__main__":
    unittest.main()
