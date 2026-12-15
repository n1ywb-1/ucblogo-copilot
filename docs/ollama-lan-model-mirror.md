# Ollama LAN Model Mirror

## Status

The primary UCBLogo development host is also the Ollama model mirror for the
maintainer's LAN. The topology was verified on 2026-12-15 UTC:

| Role | Hostname | LAN address | Ollama service |
| --- | --- | --- | --- |
| Model mirror | `jeff-Lemur-Pro` | `192.168.1.198` | loopback-only at `127.0.0.1:11434` |
| Consumer node | `jeff-Latitude-E6420` | `192.168.1.172` | offline after a crash; last verified listening at `0.0.0.0:11434` |

At 02:36 and 02:37 UTC, the mirror reached the consumer over SSH with the
maintainer's existing key, identified it as `jeff-Latitude-E6420`, and returned
the consumer's Ollama inventory. At 02:42 and 02:43 UTC, equivalent checks
failed with `No route to host`. The maintainer confirmed that the consumer had
crashed. Treat SSH and Ollama access as unavailable until the consumer restarts.

When the consumer is available, verify access from the mirror with:

```sh
ssh -o BatchMode=yes 192.168.1.172 \
  'hostname; ollama --version; ollama list'
```

Both services currently run as the `ollama` user and keep their model stores in
`/usr/share/ollama/.ollama/models`.

As of the verified date, the consumer row above is the only other Ollama server
on the maintainer's LAN.

## What "model mirror" means

The mirror is the preferred first stop for acquiring and retaining model
artifacts before distributing them to other LAN Ollama nodes. It is not an HTTP
or OCI registry. A consumer cannot point Ollama at another Ollama daemon and
run `ollama pull` to copy that daemon's installed models.

An Ollama model pull on the mirror downloads from the model's configured
upstream registry and stores the resulting manifests and blobs locally. The
maintainer can then stage that content over SSH and install it into a consumer's
Ollama model store.

Keep the mirror's API loopback-only. Its role as a model source is satisfied by
SSH access and does not require exposing port 11434 to the LAN. The consumer can
use its own network listener for inference.

## Add a model to the mirror

On the mirror, pull and verify the exact requested tag:

```sh
ollama pull MODEL-TAG
ollama list
ollama show MODEL-TAG
```

Do not rename or copy an opaque model file by itself. Ollama models are
represented by a manifest and one or more content-addressed blobs.

## Verify a LAN consumer

Run the access and inventory checks from the mirror:

```sh
ssh -o BatchMode=yes 192.168.1.172 \
  'hostname; systemctl is-active ollama; ollama list'
```

Also check that the consumer has enough free space for a complete staging copy
and the final installed model store:

```sh
ssh -o BatchMode=yes 192.168.1.172 \
  'df -h /home /usr/share/ollama'
```

If either SSH check fails, stop. Do not weaken SSH host verification or expose
the Ollama API as a workaround.

## Distribute the mirror store

The current distribution procedure copies the complete readable model store.
It intentionally merges rather than deleting models that exist only on the
consumer.

1. Stage the mirror's manifests and blobs on the consumer. The `metadata`
   directory is Ollama-local cache data and is excluded:

   ```sh
   ssh 192.168.1.172 \
     'mkdir -p /home/jeff/.cache/ollama-model-mirror'
   rsync -aH --numeric-ids --exclude=metadata/ \
     /usr/share/ollama/.ollama/models/ \
     192.168.1.172:/home/jeff/.cache/ollama-model-mirror/
   ```

2. Open an interactive administrative session on the consumer. Stop Ollama,
   merge the staged store into its service-owned store, restore ownership, and
   restart it:

   ```sh
   ssh -t 192.168.1.172
   sudo systemctl stop ollama
   sudo rsync -aH --numeric-ids \
     /home/jeff/.cache/ollama-model-mirror/ \
     /usr/share/ollama/.ollama/models/
   sudo chown -R ollama:ollama /usr/share/ollama/.ollama/models
   sudo systemctl start ollama
   exit
   ```

3. Verify the service and exact model tag from the mirror:

   ```sh
   ssh -o BatchMode=yes 192.168.1.172 \
     'systemctl is-active ollama; ollama list; ollama show MODEL-TAG'
   ```

4. After successful verification, remove the staging copy during the next
   approved maintenance window:

   ```sh
   ssh 192.168.1.172 \
     'rm -rf -- /home/jeff/.cache/ollama-model-mirror'
   ```

Run a store update only when the target service can be stopped. Do not copy into
`/usr/share/ollama/.ollama/models` while the consumer is serving requests, and
do not add `--delete` to the destination copy.

## Add another consumer

Before adding a new hostname or address:

1. Confirm SSH key access from the mirror.
2. Record the Ollama service user, model store, listener, and free space.
3. Verify the consumer's `ollama --version` is compatible with the mirror.
4. Update the node table in this document.
5. Add an inference-only endpoint to
   [sync_ollama_vscode.py](../scripts/sync_ollama_vscode.py)
   only if that consumer is intended for VS Code model access.

Adding a consumer to the model mirror documentation does not authorize exposing
its Ollama API to networks outside the maintainer's LAN.

<!-- Co-authored by GitHub Copilot. Scope: LAN Ollama mirror runbook. Model and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable. Elapsed wall-clock time: partial 00:09:00. -->
