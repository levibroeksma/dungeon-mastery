use dungeon_mastery_domain::{health_check, HealthStatus};

#[test]
fn liveness_reports_healthy_without_a_worker_or_external_services() {
    assert_eq!(health_check(), HealthStatus::Healthy);
}
