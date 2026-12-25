# Restart the gateway

1. Drain one node with `gwctl drain <node>`.
2. Restart it with `gwctl restart <node>`.
3. Wait for `gwctl status` to say ready, then take the next node.
