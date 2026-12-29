// How the trade of a place (plan::Trade) colours its roofs, the same from the street, on the map and from
// orbit. In the order of plan.rs: of all sorts, towers of affairs, homes, industry, the port, the seat of
// power, homes in steps, gardens, games.
fn trade_tint(trade: i32) -> vec3f {
    switch (trade) {
        case 1: { return vec3f(0.86, 0.93, 1.03); }
        case 2: { return vec3f(1.09, 1.03, 0.92); }
        case 3: { return vec3f(0.86, 0.75, 0.66); }
        case 4: { return vec3f(1.05, 1.07, 1.09); }
        case 5: { return vec3f(1.22, 1.18, 1.10); }
        case 6: { return vec3f(1.01, 1.00, 0.98); }
        case 7: { return vec3f(0.88, 0.96, 0.78); }
        case 8: { return vec3f(1.01, 0.94, 0.90); }
        default: { return vec3f(1.0); }
    }
}
// Its roofs from above: gardens are lawns and trees more than stone.
fn traded(c: vec3f, trade: i32) -> vec3f {
    return mix(c * trade_tint(trade), vec3f(0.050, 0.078, 0.028), select(0.0, 0.52, trade == 7));
}
// The mean of a whole district of it: among great towers one mostly sees down into the streets.
fn spread(c: vec3f, trade: i32) -> vec3f { return traded(c, trade) * select(1.0, 0.64, trade == 1); }
