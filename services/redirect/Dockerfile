FROM ubuntu:24.04 AS build
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    build-essential cmake git ca-certificates pkg-config libcurl4-openssl-dev libasio-dev nlohmann-json3-dev \
    && rm -rf /var/lib/apt/lists/*
RUN git clone --depth 1 https://github.com/CrowCpp/Crow.git /tmp/Crow
WORKDIR /tmp/Crow
RUN cmake -S . -B build -DCROW_BUILD_EXAMPLES=OFF -DCROW_BUILD_TESTS=OFF -DCROW_BUILD_TOOLS=OFF \
    && cmake --build build --parallel 2 && cmake --install build
WORKDIR /src
COPY CMakeLists.txt main.cpp ./
RUN cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --parallel 2

FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends libcurl4 ca-certificates && rm -rf /var/lib/apt/lists/* \
    && useradd --system --uid 10001 appuser
COPY --from=build /src/build/redirect /usr/local/bin/redirect
USER appuser
EXPOSE 8081
CMD ["/usr/local/bin/redirect"]
