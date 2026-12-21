// Private subprocess of grant_helper.py. All values are synthetic.
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {execFileSync} from "node:child_process"
import {writeContract} from "../probe_write_contract.mjs"

const c = JSON.parse(readFileSync(0, "utf8"))
const snapshot = () => [c.note, c.log].map(path => readFileSync(path, "utf8"))
const before = snapshot()
const request = id => ({host: c.host, session_id: c.session, turn_id: "turn",
    tool_use_id: id, repo: process.cwd(), topic: "repo", line: c.line})
let calls = 0
function marker(action, session = c.session) {
    const reply = execFileSync("bash", [c.helper, action, session], {encoding: "utf8", timeout: 5000})
    assert.ok(reply.startsWith(action === "pause" ? "Saving paused" : "Saving resumed"))
}

marker("resume")
function generation() {
    const path = process.env.HOME + "/.claude/self-improve/paused/" + c.session
    return readFileSync(path, "utf8").trim().split(" ")[2] || ""
}

function dispatch(req, decision, reviewed) {
    assert.equal(decision, "approved")
    calls++
    const reply = execFileSync("bash", [c.helper, "note", req.topic, "--session", req.session_id,
        "--expect-sha256", c.digest, "--replace", c.old], {
        input: req.line + "\n", encoding: "utf8", timeout: 5000,
        env: {...process.env, REVIEW_FD: "3", REVIEW_GENERATION: reviewed},
        stdio: ["pipe", "pipe", "pipe", c.fd]
    })
    if (reply.startsWith("Saved:")) return true
    if (c.guarded && c.invisible && calls === 1)
        assert.equal(reply.trim(), "Not changed: session changed since review.")
    else assert.ok(reply.startsWith("Not saved: saving is paused"))
    return false
}

writeContract(fixture => {
    const writer = fixture(dispatch, generation)
    function denied(req, expectedCalls) {
        const state = snapshot()
        assert.equal(writer.save(req), false)
        assert.equal(calls, expectedCalls)
        assert.deepEqual(snapshot(), state)
    }
    const first = request("first")
    writer.decide(first, "approved")
    marker("pause")
    if (!c.invisible) {
        writer.pause(true)
        marker("resume")
        writer.pause(false)
        denied(first, 0)

        const mismatch = request("changed")
        writer.decide(mismatch, "approved")
        denied({...mismatch, line: "Other text."}, 0)
        denied(mismatch, 0)

        const external = request("external")
        writer.decide(external, "approved")
        marker("pause")
        denied(external, 1)
        marker("resume")
        denied(external, 1)
        writer.decide(external, "approved")
        denied(external, 1)
    } else {
        // Negative control. Neither transition reaches the contract.
        marker("resume")
    }
    assert.deepEqual(snapshot(), before)
    const vulnerable = c.invisible && !c.guarded
    if (c.invisible && c.guarded) {
        denied(first, 1)
        denied(first, 1)
    }
    const last = vulnerable ? first : request("fresh")
    if (!vulnerable) {
        writer.decide(last, "approved")
        marker("pause", "peer")
        marker("resume", "peer")
    }
    assert.equal(writer.save(last), true)
    const [note, log] = snapshot()
    assert.ok(!note.includes(c.old) && note.includes(c.line))
    assert.ok(log.startsWith(before[1]) && log.slice(before[1].length).includes(c.line))
    denied(last, vulnerable ? 1 : 2)
    console.log(c.host, c.guarded ? "generation" : "control", vulnerable ? "unobserved pause cycle allowed stale write" :
        c.invisible ? "missed cycle blocked, fresh save passed" : "one-use checks passed")
})
