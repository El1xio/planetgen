//! Puts the icon of planetgen in the .exe: the one Explorer and the taskbar show.

fn main() {
    let icon = "../planetgen-app/assets/planetgen.ico";
    println!("cargo:rerun-if-changed=build.rs");
    println!("cargo:rerun-if-changed={icon}");
    if std::env::var("CARGO_CFG_TARGET_OS").as_deref() != Ok("windows") {
        return;
    }
    // Without a resource compiler the program is the same, only without its icon.
    if let Err(e) = winresource::WindowsResource::new().set_icon(icon).set("ProductName", "planetgen").compile() {
        println!("cargo:warning=no icon in the .exe: {e}");
    }
}
