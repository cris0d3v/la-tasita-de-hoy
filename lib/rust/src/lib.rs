// ! El cliente solo lee la cache; refresh() delega en el descargador unico.

use serde::Deserialize;
use std::env;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

const SOURCE: &str = "https://www.bcv.org.ve/";
const CODES: [&str; 5] = ["USD", "EUR", "CNY", "TRY", "RUB"];

#[derive(Debug, Clone, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct BcvSnapshot {
    pub schema_version: i32,
    pub source: String,
    pub fetched_at: String,
    pub value_date: String,
    pub currency: String,
    pub unit: String,
    pub rates: std::collections::HashMap<String, f64>,
}

fn home() -> PathBuf {
    env::var_os("HOME")
        .or_else(|| env::var_os("USERPROFILE"))
        .map(PathBuf::from)
        .unwrap_or_default()
}

pub fn cache_path(explicit: Option<&Path>) -> Option<PathBuf> {
    if let Some(path) = explicit {
        return Some(path.to_path_buf());
    }
    if let Ok(file) = env::var("BCV_CACHE_FILE") {
        return Some(PathBuf::from(file));
    }
    let dir = env::var("BCV_CACHE_DIR")
        .map(PathBuf::from)
        .unwrap_or_else(|_| home().join(".bcv-scraper/cache"));
    if !dir.is_dir() {
        return None;
    }
    fs::read_dir(dir)
        .ok()?
        .filter_map(Result::ok)
        .map(|entry| entry.path())
        .filter(|path| {
            path.is_file()
                && path
                    .file_name()
                    .and_then(|name| name.to_str())
                    .is_some_and(|name| name.starts_with("bcv-") && name.ends_with(".json"))
        })
        .max()
}

fn check(snapshot: &BcvSnapshot) -> Result<(), String> {
    if snapshot.schema_version != 1 || snapshot.source != SOURCE {
        return Err("snapshot invalido".into());
    }
    if snapshot.rates.len() != 5
        || CODES.iter().any(|code| snapshot.rates.get(*code).map_or(true, |v| *v <= 0.0))
    {
        return Err("tasas invalidas".into());
    }
    Ok(())
}

pub fn get_snapshot(file: Option<&Path>) -> Result<Option<BcvSnapshot>, String> {
    let Some(path) = cache_path(file) else {
        return Ok(None);
    };
    let text = fs::read_to_string(path).map_err(|exc| exc.to_string())?;
    let snapshot: BcvSnapshot = serde_json::from_str(&text).map_err(|exc| exc.to_string())?;
    check(&snapshot)?;
    Ok(Some(snapshot))
}

pub fn get_rate(code: &str, file: Option<&Path>) -> Result<Option<f64>, String> {
    Ok(get_snapshot(file)?.and_then(|snapshot| snapshot.rates.get(&code.to_uppercase()).copied()))
}

pub fn get_usd_rate(file: Option<&Path>) -> Result<Option<f64>, String> {
    get_rate("USD", file)
}

pub fn get_value_date(file: Option<&Path>) -> Result<Option<String>, String> {
    Ok(get_snapshot(file)?.map(|snapshot| snapshot.value_date))
}

fn find_core() -> Option<String> {
    env::current_dir()
        .ok()?
        .ancestors()
        .map(|dir| dir.join("core/bcv_core.py"))
        .find(|path| path.is_file())
        .map(|path| path.to_string_lossy().into_owned())
}

pub fn refresh(file: Option<&Path>) -> Result<BcvSnapshot, String> {
    let configured = env::var("BCV_FETCH_COMMAND").unwrap_or_default();
    let status = if !configured.trim().is_empty() {
        Command::new(configured.trim()).status().map_err(|exc| exc.to_string())?
    } else {
        let python = env::var("BCV_PYTHON")
            .unwrap_or_else(|_| if cfg!(windows) { "python" } else { "python3" }.to_string());
        let core = env::var("BCV_CORE")
            .or_else(|_| find_core().ok_or("no se encontro core/bcv_core.py; define BCV_CORE".to_string()))?;
        Command::new(python)
            .arg(core)
            .arg("refresh")
            .status()
            .map_err(|exc| exc.to_string())?
    };
    if !status.success() {
        return Err("fallo el descargador".into());
    }
    get_snapshot(file)?.ok_or_else(|| "no hay snapshot tras refresh".to_string())
}
