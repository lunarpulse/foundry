# Use the verified offline staging context from w23cand/build_context.py.
# The preloaded base supplies Python and Git. The staged inputs pin rustain,
# its offline toolchain and vendor sources, and the candidate worker/adapter.
ARG BASE_REPO
ARG BASE_SHA256
FROM ${BASE_REPO}@sha256:${BASE_SHA256}
COPY toolchain/ /opt/foundry/toolchain/
COPY vendor/ /opt/foundry/vendor/
COPY --chmod=0555 rustain /opt/foundry/bin/rustain
COPY --chmod=0555 die.py /opt/foundry/die
COPY --chmod=0555 worker.py /opt/foundry/worker.py
COPY --chmod=0555 model-client.py /opt/foundry/model-client
USER 65534:65534
WORKDIR /work
ENTRYPOINT ["/usr/bin/python3","-I","/opt/foundry/worker.py"]
