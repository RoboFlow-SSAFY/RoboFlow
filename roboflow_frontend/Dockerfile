# ---------- Build stage ----------
    FROM node:20-alpine AS build
    WORKDIR /app
    
    # corepack → pnpm/yarn도 자동대응 가능
    RUN corepack enable || true
    
    # 의존성 먼저 (캐시 이점)
    COPY package*.json ./
    RUN npm ci --no-audit --no-fund || npm install --no-audit --no-fund
    
    # 소스 복사 & 빌드
    COPY . .
    # TypeScript 설정파일(next.config.ts) 대비
    RUN npm install -D typescript@latest --no-audit --no-fund || true
    RUN npm run build
    
    # ---------- Runtime stage ----------
    FROM node:20-alpine AS runtime
    ENV NODE_ENV=production \
        NEXT_TELEMETRY_DISABLED=1 \
        PORT=3000 \
        HOSTNAME=0.0.0.0
    
    WORKDIR /app
    # 러ntime에 필요한 파일만 복사
    COPY --from=build /app/package*.json ./
    RUN npm ci --only=production --no-audit --no-fund || npm install --omit=dev --no-audit --no-fund
    
    COPY --from=build /app/.next ./.next
    COPY --from=build /app/public ./public
    # (필요 시) .next/static 외 정적 에셋 포함
    
    EXPOSE 3000