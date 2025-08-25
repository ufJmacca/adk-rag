FROM python

ARG PUID=1000
ARG PGID=1000

RUN apt-get update
RUN addgroup --gid $PGID appuser && adduser --uid $PUID --gid $PGID --shell /bin/bash appuser


WORKDIR /app

COPY . .

# Install Node js for gemini
RUN apt-get install -y nodejs npm

RUN node -v
RUN npm -v

# Install Gemini CLI
RUN npm install -g @google/gemini-cli

RUN pip install -r requirements.txt

USER appuser

ENTRYPOINT [ "bash" ]