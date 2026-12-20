//! Pure application core for the foundation technical proof.

/// Process liveness, independent of transport and external services.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum HealthStatus {
    Healthy,
}

/// Reports application liveness without probing external services.
///
/// ```
/// use dungeon_mastery_domain::{health_check, HealthStatus};
///
/// assert_eq!(health_check(), HealthStatus::Healthy);
/// ```
pub fn health_check() -> HealthStatus {
    HealthStatus::Healthy
}
