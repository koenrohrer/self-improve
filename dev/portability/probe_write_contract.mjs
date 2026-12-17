// Offline D4/D5 contract. Run with node dev/portability/probe_write_contract.mjs.
// The one-second lifetime is a boundary fixture, not a product setting.
// Only plain synthetic data, one in-memory authority and one outstanding
// request. No authentication, durable state, parallel writers or host I/O.
// Never use this as a guard. grant_helper.py supplies an offline dispatch.
export function writeContract(exercise) {
    // Test double only. The trusted side owns the clock, pause state and
    // one pending decision. No permission is accepted from the note payload.
    function fixture(dispatch, review) {
        const notes = []
        const log = []
        let now = 100
        let paused = false
        let pending = null
        const used = new Set()
        const fields = ["host", "session_id", "turn_id", "tool_use_id", "repo", "topic", "line"]
        function valid(request) {
            return request && ["codex", "copilot"].includes(request.host) &&
                fields.every(k => typeof request[k] === "string" && request[k].trim()) &&
                Object.keys(request).length === fields.length
        }
        const identity = r => JSON.stringify(fields.slice(0, 4).map(k => r[k]))
        return {
            notes, log,
            advance(ms) { now += ms },
            // A different process changes the marker without clearing this grant.
            externalPause() { paused = true },
            pause(value) { paused = value; pending = null },
            // Every attempt invalidates the previous grant, including a failed hook.
            decide(request, decision) {
                pending = null
                if (!valid(request) || used.has(identity(request))) return
                used.add(identity(request))
                if (decision !== "approved" && decision !== "user-confirmed") return
                if (paused && decision !== "user-confirmed") return
                pending = {snapshot: {...request}, issued: now, decision, review: review?.()}
            },
            save(request) {
                const grant = pending
                pending = null
                if (!grant || !valid(request) || !Number.isFinite(now) || now < grant.issued || now - grant.issued >= 1000)
                    return false
                if (paused && grant.decision !== "user-confirmed") return false
                if (fields.some(k => request[k] !== grant.snapshot[k])) return false
                if (dispatch) return dispatch(grant.snapshot, grant.decision, grant.review)
                notes.push(grant.snapshot.line)
                log.push(grant.snapshot.tool_use_id)
                return true
            }
        }
    }

    if (exercise) return exercise(fixture)
    let checks = 0
    function check(ok, label) {
        if (!ok) throw new Error(label)
        checks++
    }
    for (const host of ["codex", "copilot"]) {
        // Synthetic normalized input. Copilot mapping has not been established.
        const req = {host, session_id: "sample", turn_id: "first", tool_use_id: "call1",
                     repo: "garden", topic: "charts", line: "Use violet labels."}
        const next = {...req, tool_use_id: "call2"}
        function denied(writer, request, label) {
            const before = JSON.stringify([writer.notes, writer.log])
            check(!writer.save(request) && before === JSON.stringify([writer.notes, writer.log]), label)
        }
        denied(fixture(), req, "no hook")
        for (const failure of [undefined, "exit1", "exit2", "timeout", "malformed", "empty", "deny"]) {
            const writer = fixture()
            writer.decide(req, "approved")
            writer.decide(next, failure)
            denied(writer, next, "failed hook")
            const stale = fixture()
            stale.decide(req, "approved")
            stale.decide(next, failure)
            denied(stale, req, "prior grant")
        }
        for (const key of Object.keys(req)) {
            const writer = fixture()
            const edited = {...req}
            writer.decide(edited, "approved")
            edited[key] = key === "host" ? (host === "codex" ? "copilot" : "codex") : "different"
            denied(writer, edited, "changed " + key)
            denied(writer, req, "mismatch consumed grant")
            const missing = {...req}
            delete missing[key]
            const fresh = fixture()
            fresh.decide(missing, "approved")
            denied(fresh, missing, "missing " + key)
        }
        for (const elapsed of [-1, NaN, 1000, 1001]) {
            const writer = fixture()
            writer.decide(req, "approved")
            writer.advance(elapsed)
            denied(writer, req, "invalid age")
        }
        const external = fixture()
        external.decide(req, "approved")
        external.externalPause()
        denied(external, req, "external pause at save")
        const writer = fixture()
        writer.decide(req, "approved")
        writer.advance(999)
        check(writer.save(req), "fresh")
        denied(writer, req, "replay")
        writer.decide(req, "approved")
        denied(writer, req, "duplicate callback")
        writer.decide(next, "approved")
        writer.pause(true)
        denied(writer, next, "pause after approval")
        const third = {...req, tool_use_id: "call3"}
        writer.decide(third, "approved")
        denied(writer, {...third, asked: true}, "untrusted override")
        const fourth = {...req, tool_use_id: "call4", line: "Use orange labels."}
        writer.decide(fourth, "user-confirmed")
        check(writer.save(fourth), "single confirmed exception")
        denied(writer, fourth, "repeated exception")
        const fifth = {...req, tool_use_id: "call5"}
        writer.decide(fifth, "approved")
        denied(writer, fifth, "still paused")
        check(JSON.stringify(writer.notes) === JSON.stringify([req.line, fourth.line]) &&
              writer.log.join(",") === "call1,call4", "exact effects")
    }
    return checks
}

const count = writeContract()
if (count !== 100) throw new Error("unexpected check count")
