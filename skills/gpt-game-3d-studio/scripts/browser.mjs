/** Resolve the same Playwright installation for diagnostics, replay and filming. */
import {createRequire} from 'node:module'
import {existsSync, readdirSync} from 'node:fs'
import {homedir} from 'node:os'
import {join, resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

const local = createRequire(resolve('package.json'))
const skill = createRequire(import.meta.url)
const runtime = resolve('.studio-runtime/node_modules/playwright/index.mjs')
const home = homedir()
const bundled = join(home, '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs')
function findPlaywright() {
  const override = process.env.STUDIO_PLAYWRIGHT
  if (override) return local.resolve(override)
  if (existsSync(runtime)) return runtime
  for (const resolver of [local, skill]) {
    for (const name of ['playwright', '@playwright/test']) {
      try { return resolver.resolve(name) } catch {}
    }
  }
  if (existsSync(bundled)) return bundled
  throw Error('Install Playwright in the project or set STUDIO_PLAYWRIGHT to its entry file')
}
export const {chromium} = await import(pathToFileURL(findPlaywright()))
export const mac = process.platform === 'darwin'
function executable() {
  if (process.env.STUDIO_CHROME) return process.env.STUDIO_CHROME
  const cache = join(home, 'Library/Caches/ms-playwright')
  if (mac && !existsSync(chromium.executablePath()) && existsSync(cache)) {
    const builds = readdirSync(cache).filter(x=>/^chromium_headless_shell-\d+$/.test(x))
      .sort((a,b)=>Number(b.split('-').pop())-Number(a.split('-').pop()))
    for (const build of builds) {
      const file = join(cache,build,'chrome-headless-shell-mac-'+(process.arch==='arm64'?'arm64':'x64'),'chrome-headless-shell')
      if (existsSync(file)) return file
    }
  }
  return undefined
}
export const chrome = executable()
