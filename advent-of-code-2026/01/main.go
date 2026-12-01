package main

import (
	"bufio"
	"fmt"
	"os"
	"slices"
	"strconv"
)

func main() {
	f, err := os.Open("input.txt")
	if err != nil {
		panic(err)
	}

	numbers := []int{}
	s := bufio.NewScanner(f)
	for s.Scan() {
		n, err := strconv.Atoi(s.Text())
		if err != nil {
			panic(err)
		}
		numbers = append(numbers, n)
	}
	if s.Err() != nil {
		panic(err)
	}

	cnt := make(map[int]int)

	for _, n := range numbers {
		cnt[n] += 1
	}

	numswithcnt := [][2]int{}
	for k, v := range cnt {
		numswithcnt = append(numswithcnt, [2]int{k, v})
	}

	slices.SortFunc(numswithcnt, func(x, y [2]int) int {
		return (x[1] - y[1])
	})

	fmt.Println(numswithcnt[:3])

	product := numswithcnt[0][0] * numswithcnt[1][0] * numswithcnt[2][0]
	fmt.Println(product)
}

// difficulty  -

// fun factor

// cool factor
