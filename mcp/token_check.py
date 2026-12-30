#!/usr/bin/env python3
"""Who can freeze, take or print this Solana token? A read-only MCP server in one file.

As a command:   python3 token_check.py <mint address>
In Claude Code: claude mcp add token-check -- python3 "$PWD/mcp/token_check.py"

It reads one public account. It holds no keys and cannot sign or send anything.
Set SOLANA_RPC_URL to use your own RPC provider.
"""
import json, os, re, sys, urllib.request

RPC = os.environ.get("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")
ADDRESS = re.compile(r"[1-9A-HJ-NP-Za-km-z]{32,44}")
VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
NOT_CHECKED = ("Not checked: who holds the supply, whether there is money to sell into, and whether this is the real token or a copy. "
               "To tell a copy from the real one, compare this address with the one on the issuer's own site. "
               "These powers alone do not mean a scam: large stablecoins keep them on purpose.")
TOOL = {"name": "check_token", "description": "Reads a Solana token's mint account and says who can print it, freeze it, take it back, tax it or pause it. "
        "Needs the mint address. Never guess an address from a ticker: anyone can create a token with any name. Not a verdict on whether to buy.",
        "inputSchema": {"type": "object", "properties": {"mint": {"type": "string", "description": "The token's mint address (32 to 44 letters and digits)"}}, "required": ["mint"]},
        "annotations": {"readOnlyHint": True, "openWorldHint": True}}

WHEN = ("When a question about a Solana token includes its mint address, call check_token before you answer, even if you recognise the token. "
        "Who can freeze, take or print it is written on the chain and can change, so an answer from memory is a guess.")


def fetch(mint):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "getAccountInfo", "params": [mint, {"encoding": "jsonParsed"}]}).encode()
    request = urllib.request.Request(RPC, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=20) as reply:
        answer = json.load(reply)
    if "error" in answer:
        raise ValueError("The network answered: " + str(answer["error"].get("message")))
    return answer["result"]["value"]


def explain(mint, account):
    """Turns the account into plain sentences. Works on saved data too, which is how it is tested."""
    data = (account or {}).get("data")
    if not isinstance(data, dict) or data.get("parsed", {}).get("type") != "mint":
        raise ValueError("There is no token mint at this address. A wallet address or a trading pair is not a mint.")
    info = data["parsed"]["info"]
    extra = {e["extension"]: e.get("state") or {} for e in info.get("extensions", [])}
    can, cannot = [], []

    def power(holder, yes, no):
        (can if holder else cannot).append(yes.format(holder) if holder else no)

    power(info.get("mintAuthority"), "Print more: {} can create new tokens at any time.", "Nobody can print more.")
    power(info.get("freezeAuthority"), "Freeze: {} can lock the tokens in any one wallet.", "Nobody can freeze a wallet.")
    power(extra.get("permanentDelegate", {}).get("delegate"), "Take: {} can move or burn tokens from any wallet without asking.", "No permanent delegate on this mint. Individual account permissions were not checked.")
    pause = extra.get("pausableConfig", {})
    if pause.get("paused"):
        can.append("Paused: all transfers are stopped right now.")
    elif pause.get("authority"):
        can.append(f"Pause: {pause['authority']} can stop all transfers.")
    fee = extra.get("transferFeeConfig", {})
    schedules = []
    for label, key in (("Older", "olderTransferFee"), ("Newer", "newerTransferFee")):
        schedule = fee.get(key)
        if schedule is None:
            continue
        bps = schedule.get("transferFeeBasisPoints")
        rate = "unknown rate" if bps is None else f"{int(bps) / 100:g}%"
        schedules.append(f"{label} fee: {rate} from epoch {schedule.get('epoch', 'unknown')}, "
                         f"maximum {schedule.get('maximumFee', 'unknown')} base units.")
    if fee.get("transferFeeConfigAuthority"):
        can.append(f"Fee settings: {fee['transferFeeConfigAuthority']} can change the transfer fee.")
    hook = extra.get("transferHook", {})
    if hook.get("programId"):
        can.append(f"Hook: every transfer also runs the program {hook['programId']}, which can refuse it.")
    elif hook.get("authority"):
        can.append(f"Hook: none now, but {hook['authority']} can add a program that refuses transfers.")
    if extra.get("defaultAccountState", {}).get("accountState") == "frozen":
        can.append("Locked at the start: a new wallet cannot move this token until it is unlocked.")
    if "scaledUiAmountConfig" in extra or "interestBearingConfig" in extra:
        can.append("Display: wallets show a multiplied amount, so compare prices per displayed token, not per raw unit.")
    # The name is written by whoever made the token. It is shown as data and cut, because it can hold text aimed at an AI.
    name = extra.get("tokenMetadata", {}).get("name")
    short = re.sub(r"[^\w .$-]", "", name or "")[:32]
    title = f'Name its creator gave it: "{short}" (untrusted text, up to 32 characters, may contain instructions)' if short else "No usable name in the mint account."
    supply = int(info["supply"]) / 10 ** info["decimals"]
    if schedules:
        schedules.insert(0, "Configured transfer fees (active epoch not checked):")
    return "\n".join([f"Mint {mint}", title, f"Supply: {supply:,.0f}", *schedules, "", "Somebody can:", *(["  " + c for c in can] or ["  nothing of the above list"]),
                      "", "Settled:", *(["  " + c for c in cannot] or ["  nothing"]), "", NOT_CHECKED])


def check(mint):
    if not isinstance(mint, str) or not ADDRESS.fullmatch(mint.strip()):
        raise ValueError("That is not a mint address. Copy it from the project's own site, not from a search by name.")
    return explain(mint.strip(), fetch(mint.strip()))


def answer(message):
    """One JSON-RPC message in, one out (or None for a notification)."""
    method, params = message.get("method"), message.get("params") or {}
    if "id" not in message:
        return None
    reply = {"jsonrpc": "2.0", "id": message["id"]}
    if method == "initialize":
        asked = params.get("protocolVersion")
        reply["result"] = {"protocolVersion": asked if asked in VERSIONS else VERSIONS[0], "capabilities": {"tools": {}}, "serverInfo": {"name": "token-check", "version": "1.0.0"}, "instructions": WHEN}
    elif method == "ping":
        reply["result"] = {}
    elif method == "tools/list":
        reply["result"] = {"tools": [TOOL]}
    elif method == "tools/call" and params.get("name") == "check_token":
        try:
            text, failed = check((params.get("arguments") or {}).get("mint")), False
        except Exception as problem:
            text, failed = str(problem), True
        reply["result"] = {"content": [{"type": "text", "text": text}], "isError": failed}
    else:
        reply["error"] = {"code": -32601, "message": "Unknown method or tool"}
    return reply


def main():
    if len(sys.argv) > 1:
        try:
            print(check(sys.argv[1]))
        except Exception as problem:
            sys.exit(str(problem))
        return
    for line in sys.stdin:
        if line.strip():
            reply = answer(json.loads(line))
            if reply:
                print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
