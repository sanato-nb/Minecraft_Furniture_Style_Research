FROM docker.io/library/python@sha256:5e965ab0300c6aed2ba5f7446df50334c6895177533418954f4ab5f72cefb9a7 AS python
FROM docker.io/library/ubuntu@sha256:985be7c735afdf6f18aaa122c23f87d989c30bba4e9aa24c8278912aac339a8d
COPY --from=python /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt
ARG SOURCE_DATE_EPOCH=1763942400
ENV LC_ALL=C.UTF-8 TZ=UTC LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe LP_NUM_THREADS=2 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
RUN set -eux; \
    rm /etc/apt/apt.conf.d/docker-clean; \
    mkdir -p /opt/p05; \
    echo 'APT::Snapshot "20261123T000000Z";' > /etc/apt/apt.conf.d/50p05-snapshot; \
    apt-get update -o Acquire::Check-Valid-Until=false; \
    apt-cache policy blender blender-data libsndfile1 libgl1-mesa-dri libglx-mesa0 > /opt/p05/apt-policy.txt; \
    export DEBIAN_FRONTEND=noninteractive; \
    set -- blender=4.0.2+dfsg-1ubuntu8 blender-data=4.0.2+dfsg-1ubuntu8 xvfb xauth mesa-utils libegl1 libgl1-mesa-dri libglx-mesa0; \
    apt-get install -y --no-install-recommends --download-only "$@"; \
    (cd /var/cache/apt/archives && sha256sum *.deb > /opt/p05/debs.sha256 && sha256sum -c /opt/p05/debs.sha256); \
    apt-get install -y --no-install-recommends --no-download "$@"; \
    dpkg-query -W -f='${binary:Package}\t${Version}\t${Architecture}\n' | sort > /opt/p05/packages.tsv; \
    echo 'aab13f2e20400a7bc161813151acfe4586889aa964624f7a0bcfdfc066f9749d  /usr/bin/blender' | sha256sum -c; \
    find /var/log -type f -exec truncate -s 0 {} +; \
    rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*.deb /var/cache/ldconfig/aux-cache
COPY --from=python /usr/local /usr/local
COPY wheels /opt/p05/wheels
COPY requirements.txt /opt/p05/requirements.txt
RUN set -eux; \
    ldconfig; \
    rm -f /var/cache/ldconfig/aux-cache; \
    echo '837a48d7afd08447fb43e28b282026fadb59368620072e57e01f66d12977e5ce  /usr/local/bin/python3.12' | sha256sum -c; \
    python -c 'import sys; assert sys.version_info[:3] == (3,12,16), sys.version'; \
    python -m pip install --no-index --find-links=/opt/p05/wheels --require-hashes --no-deps --no-compile -r /opt/p05/requirements.txt
