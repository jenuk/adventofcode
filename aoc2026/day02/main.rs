use rustc_hash::FxHashMap;

fn parse(content: &str) -> &str {
    content.trim()
}

fn task1(content: &str) -> i64 {
    let colors: FxHashMap<char, i64> = [('r', 0), ('o', 1), ('y', 2), ('g', 3), ('b', 4), ('v', 5)]
        .into_iter()
        .collect();
    let mut pos_m = 0;
    let mut pos_r = 0;
    for c in content.chars() {
        if colors[&c] <= pos_r {
            pos_m += 1;
        }
        pos_r = colors[&c];
    }
    6 * pos_m + pos_r
}

fn task2(content: &str) -> i64 {
    let mut counts: FxHashMap<char, i64> = FxHashMap::default();
    for char in content.chars() {
        *counts.entry(char).or_insert(0) += 1;
    }
    let mut total = 1;
    let mut skip = 0;
    for char in "rvbgyo".chars() {
        if !counts.contains_key(&char) {
            skip += 1;
            continue
        }
        total += (5 - skip) + 6 * (counts[&char] - 1);
        skip = 0;
    }
    total
}

fn main() {
    let content = std::fs::read_to_string("day02/input").expect("Could not open input file");
    let t_start = std::time::Instant::now();
    let content = parse(&content);
    let t0 = std::time::Instant::now();

    let res1 = task1(content);
    let t1 = std::time::Instant::now();
    let res2 = task2(content);
    let t2 = std::time::Instant::now();

    println!("Result 1: {}", res1);
    println!("Result 2: {}", res2);

    println!("Time prepare: {:#?}", t0 - t_start);
    println!("Time part 1: {:#?}", t1 - t0);
    println!("Time part 2: {:#?}", t2 - t1);
}
