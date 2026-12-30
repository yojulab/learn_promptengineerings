FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Asia/Seoul \
    LANG=ko_KR.UTF-8 \
    LC_ALL=ko_KR.UTF-8 \
    PYTHONPATH=/apps/learn_promptengineerings

RUN apt-get update && apt-get install -y --no-install-recommends \
    git curl gcc g++ locales tzdata \
    && sed -i '/ko_KR.UTF-8/s/^# //g' /etc/locale.gen \
    && locale-gen \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

WORKDIR /apps/learn_promptengineerings
COPY . /apps/learn_promptengineerings
RUN uv pip install --system --no-cache -e .

CMD ["tail", "-f", "/dev/null"]
