package main

import (
	"fmt"
	"os"
	"slices"
	"strings"
)

func main() {

	lineb, err := os.ReadFile("input.txt")
	if err != nil {
		panic(err)
	}

	line := strings.TrimSpace(string(lineb))
	fmt.Println(line)

	color := "roygbv"
	cidx := 0
	total := 0

	// rvbgyo

	position := [26]byte{}
	position['r'-'a'] = 0
	position['v'-'a'] = 1
	position['b'-'a'] = 2
	position['g'-'a'] = 3
	position['y'-'a'] = 4
	position['o'-'a'] = 5

	for idx := range line {
		c := line[idx]

		cidx = (cidx + 1) % 6
		total += 1

		for color[cidx] != c {
			cidx = (cidx + 1) % 6
			total += 1
		}
	}
	// fmt.Println(total)

	linesb := []byte(line)
	// fmt.Println(linesb)

	slices.SortFunc(linesb, func(x, y byte) int {
		return int(position[x-'a']) - int(position[y-'a'])
	})

	// fmt.Println(string(linesb))

	line = string(linesb)
	color = "roygbv"
	cidx = 0
	total = 0
	for idx := range line {
		c := line[idx]

		cidx = (cidx + 1) % 6
		total += 1

		for color[cidx] != c {
			cidx = (cidx + 1) % 6
			total += 1
		}
	}

	fmt.Println(total)
}
