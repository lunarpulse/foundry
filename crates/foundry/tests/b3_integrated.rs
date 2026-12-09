//! W5 frozen ordinary-launcher register.
#![cfg(all(feature = "product-pack-pins", feature = "p2-test-support", unix))]
#![allow(dead_code)]
#[path = "support/b3/w5_orders.rs"]
mod orders;

#[test]
fn ordinary_product_orders() {
    orders::run_orders(true);
}
