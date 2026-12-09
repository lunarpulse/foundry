//! W5 pipe development control.
#![cfg(all(feature = "product-pack-pins", feature = "p2-test-support", unix))]
#![allow(dead_code)]
#[path = "support/b3/w5_orders.rs"]
mod orders;

#[test]
fn pipe_product_orders() {
    if let Some(root) = std::env::var_os("B3_W5_FORWARD") {
        return orders::interrupted_controller(std::path::Path::new(&root));
    }
    orders::run_orders(false);
}
