// ABOUTME: Main entry point for the Rust application

fn greeting() -> &'static str {
    "Hello, world!"
}

fn main() {
    println!("{}", greeting());
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_greeting() {
        // TODO: Add meaningful tests
        assert_eq!(greeting(), "Hello, world!");
    }
}
