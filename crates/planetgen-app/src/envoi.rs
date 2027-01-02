//! Sends what was set by hand (key K, edition.rs) to GitHub, as one commit of `reglages-objets.json` alone on `main`.
//!
//! Without a working copy: the commit is made from the last `main` of GitHub in an index of its own, so that neither the
//! files, nor the index, nor the branches of the folder are touched, whatever is being done there. Never by force: when
//! someone else was faster, it is made again on top of theirs.

use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};

use planetgen_render::{TOUCHES_FILE, Touches};

/// Where the last `main` of GitHub is kept, a name nothing else uses.
const TIP: &str = "refs/planetgen/reglages";
/// How often it is tried when others push at the same time.
const TRIES: usize = 5;

/// The repository it is sent from: `PLANETGEN_DEPOT`, or else the one of the sources beside the program or around it.
/// (A capture, which may be a test, takes none but the first.)
pub fn repository(capture: bool) -> Option<PathBuf> {
    if let Some(given) = std::env::var_os("PLANETGEN_DEPOT") {
        return Some(given.into());
    }
    if capture {
        return None;
    }
    let exe = std::env::current_exe().ok()?;
    let here = exe.parent()?;
    std::iter::once(here.join("src/planetgen")).chain(here.ancestors().map(Path::to_path_buf)).find(|d| d.join(".git").exists() && d.join("crates/planetgen-render").exists())
}

struct Git<'a> {
    repo: &'a Path,
    index: PathBuf,
}
impl Drop for Git<'_> {
    fn drop(&mut self) {
        let _ = std::fs::remove_file(&self.index);
    }
}
impl Git<'_> {
    /// What it answers, without the last line break.
    fn run(&self, args: &[&str], input: &str) -> Result<String, String> {
        let usual = Path::new("C:/Program Files/Git/cmd/git.exe");
        let start = |program: &Path| {
            let mut c = Command::new(program);
            c.arg("-C").arg(self.repo).args(["-c", "http.lowSpeedLimit=1000", "-c", "http.lowSpeedTime=20"]).args(args);
            c.env("GIT_INDEX_FILE", &self.index).env("GIT_TERMINAL_PROMPT", "0").env("LC_ALL", "C").env_remove("GIT_DIR").env_remove("GIT_WORK_TREE");
            c.stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped());
            #[cfg(windows)]
            {
                // (No black window over the planet.)
                use std::os::windows::process::CommandExt;
                c.creation_flags(windows_sys::Win32::System::Threading::CREATE_NO_WINDOW);
            }
            c.spawn()
        };
        let mut child = start(Path::new("git")).or_else(|e| if usual.exists() { start(usual) } else { Err(e) }).map_err(|e| format!("git ne se lance pas ({e})"))?;
        // (Dropped at once: git reads to the end.)
        child.stdin.take().expect("piped").write_all(input.as_bytes()).map_err(|e| e.to_string())?;
        let out = child.wait_with_output().map_err(|e| e.to_string())?;
        if out.status.success() {
            return Ok(String::from_utf8_lossy(&out.stdout).trim_end().to_string());
        }
        let said = String::from_utf8_lossy(&out.stderr);
        let line = said.lines().find(|l| l.starts_with("fatal:") || l.starts_with("error:") || l.contains("[rejected]") || l.contains("[remote rejected]")).or(said.lines().last()).unwrap_or("sans explication");
        Err(format!("git {} : {}", args[0], line.trim()))
    }
}

/// Puts `changes` into the file on GitHub, the rest of it as it is there; one that is neutral is taken out. The short name
/// of the commit, None if it held all of it already.
pub fn send(repo: &Path, changes: &Touches) -> Result<Option<String>, String> {
    let git = Git { repo, index: std::env::temp_dir().join(format!("planetgen-reglages-{}-{:?}.index", std::process::id(), std::thread::current().id())) };
    let names: Vec<&str> = changes.0.values().map(|t| t.nom.as_str()).collect();
    let message = format!("Réglage à la main : {}\n\nFait dans le programme, avec la touche K.\n", names.join(" ; "));
    let mut refused = String::new();
    for _ in 0..TRIES {
        git.run(&["fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "--refmap=", "origin", &format!("+refs/heads/main:{TIP}")], "")?;
        let tip = git.run(&["rev-parse", "--verify", &format!("{TIP}^{{commit}}")], "")?;
        if git.run(&["ls-tree", &tip, "crates/planetgen-render"], "")?.is_empty() {
            return Err(format!("{} n'est pas le dépôt de planetgen", repo.display()));
        }
        let old = if git.run(&["ls-tree", &tip, TOUCHES_FILE], "")?.is_empty() { "{}".into() } else { git.run(&["cat-file", "blob", &format!("{tip}:{TOUCHES_FILE}")], "")? };
        let Some(new) = merged(&old, changes)? else { return Ok(None) };
        let blob = git.run(&["hash-object", "-w", "--stdin"], &new)?;
        git.run(&["read-tree", &tip], "")?;
        git.run(&["update-index", "--add", "--cacheinfo", &format!("100644,{blob},{TOUCHES_FILE}")], "")?;
        let tree = git.run(&["write-tree"], "")?;
        let commit = git.run(&["commit-tree", &tree, "-p", &tip], &message)?;
        match git.run(&["push", "--quiet", "origin", &format!("{commit}:refs/heads/main")], "") {
            Ok(_) => return Ok(Some(commit[..commit.len().min(7)].to_string())),
            // (Someone pushed in between: once more, on top of it. Any other refusal is the last one.)
            Err(e) if e.contains("rejected") && (!e.contains("remote rejected") || ["incorrect old value", "cannot lock", "failed to update"].iter().any(|why| e.contains(why))) => refused = e,
            Err(e) => return Err(e),
        }
    }
    Err(refused)
}

/// The text of the file with these in it, None if nothing changes.
fn merged(old: &str, changes: &Touches) -> Result<Option<String>, String> {
    let mut all: serde_json::Map<String, serde_json::Value> = serde_json::from_str(old).map_err(|e| format!("{TOUCHES_FILE} sur GitHub n'est pas lisible ({e})"))?;
    let before = all.clone();
    let new: serde_json::Map<String, serde_json::Value> = serde_json::from_str(&changes.write()).expect("just written");
    for ((key, value), touch) in new.into_iter().zip(changes.0.values()) {
        if touch.is_neutral() {
            all.remove(&key);
        } else {
            all.insert(key, value);
        }
    }
    Ok((all != before).then(|| serde_json::to_string_pretty(&all).expect("plain numbers") + "\n"))
}

#[cfg(test)]
mod tests {
    use super::*;
    use planetgen_render::Touch;

    fn sh(dir: &Path, args: &[&str]) -> String {
        let out = Command::new("git").arg("-C").arg(dir).args(args).output().expect("git");
        assert!(out.status.success(), "git {args:?}: {}", String::from_utf8_lossy(&out.stderr));
        String::from_utf8_lossy(&out.stdout).trim().to_string()
    }
    fn one(key: &str, luminance: f32) -> Touches {
        Touches([(key.to_string(), Touch { nom: "Tour d'essai".into(), luminance, ..Default::default() })].into())
    }

    /// On a repository made for it: only that file goes, what others are doing there stays, and nothing is lost.
    #[test]
    fn only_the_settings_are_sent() {
        let root = std::env::temp_dir().join(format!("planetgen-envoi-{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&root);
        let (hub, mine, other) = (root.join("hub.git"), root.join("mine"), root.join("other"));
        std::fs::create_dir_all(&hub).unwrap();
        sh(&hub, &["init", "--quiet", "--bare", "-b", "main"]);
        sh(&root, &["clone", "--quiet", "hub.git", "mine"]);
        let name = |d: &Path| {
            sh(d, &["config", "user.name", "Essai"]);
            sh(d, &["config", "user.email", "essai@example.com"]);
        };
        name(&mine);
        sh(&mine, &["checkout", "--quiet", "-B", "main"]);
        std::fs::create_dir_all(mine.join("crates/planetgen-render")).unwrap();
        std::fs::write(mine.join("crates/planetgen-render/a.rs"), "un\n").unwrap();
        sh(&mine, &["add", "."]);
        sh(&mine, &["commit", "--quiet", "-m", "début"]);
        sh(&mine, &["push", "--quiet", "-u", "origin", "main"]);
        sh(&root, &["clone", "--quiet", "hub.git", "other"]);
        name(&other);

        // Work in progress: one file staged, one not, on another branch.
        sh(&mine, &["checkout", "--quiet", "-b", "chantier"]);
        std::fs::write(mine.join("crates/planetgen-render/a.rs"), "en cours\n").unwrap();
        std::fs::write(mine.join("b.rs"), "nouveau\n").unwrap();
        sh(&mine, &["add", "b.rs"]);
        let state = || [sh(&mine, &["status", "--porcelain"]), sh(&mine, &["rev-parse", "HEAD"]), sh(&mine, &["symbolic-ref", "HEAD"]), sh(&mine, &["rev-parse", "main"])];
        let before = state();

        let file = || sh(&hub, &["show", &format!("main:{TOUCHES_FILE}")]);
        assert!(send(&mine, &one("ECP/36/41", 1.7)).unwrap().is_some());
        assert_eq!(sh(&hub, &["show", "--format=", "--name-only", "main"]), TOUCHES_FILE);
        assert_eq!(Touches::read(&file()), Some(one("ECP/36/41", 1.7)));
        assert!(file().contains("1.7"), "{}", file());
        // The same again: nothing to send.
        assert_eq!(send(&mine, &one("ECP/36/41", 1.7)), Ok(None));

        // Someone else was there first, with a setting of their own: both stand.
        sh(&other, &["pull", "--quiet"]);
        send(&other, &one("ECA/1/30", 0.5)).unwrap();
        send(&mine, &one("ECP/2/30", 3.0)).unwrap();
        assert_eq!(Touches::read(&file()).unwrap().0.len(), 3);
        // Back as it was: it goes.
        send(&mine, &one("ECP/2/30", 1.0)).unwrap();
        assert_eq!(Touches::read(&file()).unwrap().0.len(), 2);
        assert_eq!(sh(&hub, &["rev-list", "--count", "main"]), "5");

        // A push between the fetch and ours is refused, then done again on top of it.
        let hook = mine.join(".git/hooks/pre-push");
        let there = other.to_string_lossy().replace('\\', "/");
        std::fs::write(&hook, format!("#!/bin/sh\n[ -f '{there}/done' ] && exit 0\ntouch '{there}/done'\nunset GIT_INDEX_FILE GIT_DIR\ncd '{there}' && git pull --quiet && echo x > c && git add c && git commit --quiet -m c && git push --quiet\n")).unwrap();
        #[cfg(unix)]
        std::fs::set_permissions(&hook, std::os::unix::fs::PermissionsExt::from_mode(0o755)).unwrap();
        assert!(send(&mine, &one("ECP/3/30", 2.0)).unwrap().is_some());
        assert_eq!(Touches::read(&file()).unwrap().0.len(), 3);
        assert_eq!(sh(&hub, &["show", "main:c"]), "x");
        assert_eq!(sh(&hub, &["rev-list", "--count", "main"]), "7");
        assert_eq!(state(), before);

        // Without a network it says so, and GitHub keeps what it had.
        sh(&mine, &["remote", "set-url", "origin", "nulle-part"]);
        assert!(send(&mine, &one("ECP/4/30", 2.0)).is_err());
        assert_eq!(state(), before);
        let _ = std::fs::remove_dir_all(&root);
    }

    #[test]
    fn what_cannot_be_read_is_not_written_over() {
        assert!(merged("<<<<<<<", &one("ECP/1/30", 2.0)).is_err());
    }
}
