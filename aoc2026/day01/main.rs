use std::{
    cmp::Reverse,
    collections::{BinaryHeap, HashMap},
};

fn parse(content: &str) -> Vec<i64> {
    content
        .lines()
        .map(|x| {
            x.trim()
                .parse()
                .unwrap_or_else(|e| panic!("Can't parse {x:?} with error {e}"))
        })
        .collect()
}

fn task1(content: &[i64]) -> i64 {
    let mut counter = HashMap::new();
    for &x in content {
        *counter.entry(x).or_insert(0) += 1;
    }

    let mut biggest = BinaryHeap::with_capacity(3);
    for (&key, &count) in &counter {
        let item = Reverse((count, key));
        if biggest.len() < 3 {
            biggest.push(item);
        } else if let Some(mut top) = biggest.peek_mut()
            && item < *top
        {
            *top = item;
        }
    }
    biggest.iter().map(|Reverse((_, key))| *key).product()
}

fn task2(content: &[i64]) -> i64 {
    let mut counter = HashMap::new();
    for &x in content {
        *counter.entry(x).or_insert(0) += 1;
    }

    let mut smallest = BinaryHeap::with_capacity(3);
    for (&key, &count) in &counter {
        let item = (count, key);
        if smallest.len() < 3 {
            smallest.push(item);
        } else if let Some(mut top) = smallest.peek_mut()
            && item < *top
        {
            *top = item;
        }
    }
    smallest.iter().map(|(_, key)| *key).product()
}

fn main() {
    let content = std::fs::read_to_string("day01/input").expect("Could not open input file");
    let t_start = std::time::Instant::now();
    let content = parse(&content);
    let t0 = std::time::Instant::now();

    let res1 = task1(&content);
    let t1 = std::time::Instant::now();
    let res2 = task2(&content);
    let t2 = std::time::Instant::now();

    println!("Result 1: {}", res1);
    println!("Result 2: {}", res2);

    println!("Time prepare: {:#?}", t0 - t_start);
    println!("Time part 1: {:#?}", t1 - t0);
    println!("Time part 2: {:#?}", t2 - t1);
}
