use bcv_scraper::{get_rate, get_snapshot, get_usd_rate, get_value_date};
use std::path::Path;

#[test]
fn lee_el_snapshot_y_las_funciones_basicas() {
    let fixture = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../data/example-snapshot.json");

    let snapshot = get_snapshot(Some(&fixture)).unwrap().unwrap();
    assert_eq!(snapshot.value_date, "2026-11-30");
    assert_eq!(get_rate("usd", Some(&fixture)).unwrap(), Some(928.5454));
    assert_eq!(get_usd_rate(Some(&fixture)).unwrap(), Some(928.5454));
    assert_eq!(get_value_date(Some(&fixture)).unwrap(), Some("2026-11-30".to_string()));
    assert_eq!(get_rate("XXX", Some(&fixture)).unwrap(), None);
}
