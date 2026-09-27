declare namespace Cloudflare {
  interface Env {
    FUNDING_REFRESH_TOKEN?: string;
    DB?: D1Database;
    BUCKET?: R2Bucket;
    FUNDING_OWNER_EMAIL?: string;
    SEC_USER_AGENT?: string;
  }
}
