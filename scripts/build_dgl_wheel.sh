#!/bin/bash
# Builds a CPU-only DGL wheel from source.
#
# DGL's own wheel host (data.dgl.ai) no longer exists, and the project no longer publishes
# Linux wheels. The GraphStorm samples in this repo install wheels built by this script from a
# pinned commit of https://github.com/dmlc/dgl, hosted at
# s3://aws-neptune-customer-samples/dgl-2-3-0/ and pinned by sha256 in the samples.
#
# Built for DGL 2.3.0 (commit 4aa02d855c2bc83a6e91034a737c90b7b87eff97) and torch 2.3.0 on an
# Amazon Linux 2023 x86_64 host with Docker:
#   git init dgl && cd dgl && git remote add origin https://github.com/dmlc/dgl.git
#   git fetch --depth 1 origin 4aa02d855c2bc83a6e91034a737c90b7b87eff97 && git checkout FETCH_HEAD
#   git submodule update --init --recursive
#   docker run --rm -v $PWD:/src/dgl -v $PWD/../dist:/dist -v <repo>/scripts:/scripts:ro \
#     quay.io/pypa/manylinux2014_x86_64@sha256:f3ba30ce0e39cd5ace96fe94e47cb9c4218e99eb1bb51610ae7a13554759d6cd \
#     bash /scripts/build_dgl_wheel.sh /src/dgl cp311-cp311 /dist      # and cp310-cp310
#
# Runs inside the quay.io/pypa/manylinux2014_x86_64 image (glibc 2.17, the same baseline as
# the PyTorch CPU wheels), so the wheel works on Amazon Linux 2 and newer.
#
# Usage: build_dgl_wheel.sh DGL_SOURCE_DIR PYTHON_TAG OUTPUT_DIR
#   DGL_SOURCE_DIR  checkout of the DGL commit, with submodules
#   PYTHON_TAG      CPython tag of the manylinux image, e.g. cp311-cp311
#   OUTPUT_DIR      where the wheel is written
set -euo pipefail

DGL_SRC=$(cd "$1" && pwd)
PYTHON_TAG=$2
OUT=$3

# Keep in sync with the samples' requirements files.
TORCH_VERSION=2.3.0
CYTHON_VERSION=3.0.11
# Newest numpy with manylinux2014 wheels; later releases need glibc 2.28 and would compile
# from source in this image.
NUMPY_VERSION=2.2.6

PY=/opt/python/${PYTHON_TAG}/bin/python
[ -x "$PY" ] || { echo "No Python for tag ${PYTHON_TAG} in this image" >&2; exit 1; }

# Build-time Python packages. torch comes from PyTorch's own index.
"$PY" -m pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu "torch==${TORCH_VERSION}"
"$PY" -m pip install --no-cache-dir --only-binary=:all: "cython==${CYTHON_VERSION}" "numpy==${NUMPY_VERSION}" setuptools wheel

export DGL_HOME=${DGL_SRC}
# The image ships CMake 4, which rejects cmake_minimum_required() below 3.5. Some of DGL's
# third-party submodules still declare older minimums.
export CMAKE_POLICY_VERSION_MINIMUM=3.5
cd "${DGL_SRC}"
rm -rf build graphbolt/build dgl_sparse/build tensoradapter/pytorch/build
mkdir build
cd build
cmake -DBUILD_TYPE=release -DUSE_CUDA=OFF -DTORCH_PYTHON_INTERPS="${PY}" ..
make -j"$(nproc)"

cd "${DGL_SRC}/python"
rm -rf build dist
"$PY" setup.py bdist_wheel --plat-name manylinux2014_x86_64 -d "${OUT}"
ls -l "${OUT}"
