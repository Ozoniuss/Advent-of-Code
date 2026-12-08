package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	f, err := os.Open("input.txt")
	if err != nil {
		panic(err)
	}

	s := bufio.NewScanner(f)

	graph := map[int][]int{}

	for s.Scan() {
		line := s.Text()
		parts := strings.Split(line, ",")

		if len(parts) > 4 {
			panic("wtf")
		}

		firsttwo := strings.Split(parts[0], "-")

		first, err := strconv.Atoi(firsttwo[0])
		if err != nil {
			panic(err)
		}
		second, err := strconv.Atoi(firsttwo[1])
		if err != nil {
			panic(err)
		}

		pint := []int{}
		for _, p := range parts[1:] {
			val, err := strconv.Atoi(p)
			if err != nil {
				panic(err)
			}
			pint = append(pint, val)
		}

		// first - source
		// second - first neighbour
		// pint - neighbours

		ns := []int{second}
		ns = append(ns, pint...)
		graph[first] = append(graph[first], ns...)

		for _, n := range ns {
			graph[n] = append(graph[n], first)
		}

	}

	if s.Err() != nil {
		panic(err)
	}

	// fmt.Println(graph)

	for k := range graph {
		// fmt.Println(k)
		// fmt.Println(explore(k, graph))
		if explore(k, graph) == true {
			fmt.Println("found it", k)
		}
	}

}

func explore(start int, graph map[int][]int) bool {
	q := []int{start}

	// distTo2026 := -1
	distTo1 := -1
	distTo2 := -1
	distTo3 := -1
	distTo1252 := -1
	distTo2026 := -1
	ret := true

	visited := map[int]struct{}{}
	visited[start] = struct{}{}
	dist := 0
	for len(q) != 0 {
		dist += 1
		next := map[int]struct{}{}

		for _, curr := range q {
			for _, ns := range graph[curr] {
				if _, ok := visited[ns]; !ok {
					next[ns] = struct{}{}
					if ns == 2026 {
						// distTo2026 = dist
					}
					if ns == 1 {
						distTo1 = dist
					}
					if ns == 2 {
						distTo2 = dist
					}
					if ns == 3 {
						distTo3 = dist
					}
					if ns == 1252 {
						distTo1252 = dist
					}
					if ns == 2026 {
						distTo2026 = dist
					}
				}
			}
		}

		if len(next)%4 != 0 {
			ret = false
		}
		q = []int{}
		for k := range next {
			q = append(q, k)
			visited[k] = struct{}{}
		}
	}

	if start == 1252 {
		fmt.Printf("from %d to %d, %d, %d, %d: %d %d %d %d\n", 1252, 1, 2, 3, 2026,
			distTo1, distTo2, distTo3, distTo2026)
	}

	if start == 2026 {
		fmt.Printf("from %d to %d, %d, %d, %d: %d %d %d %d\n", 2026, 1, 2, 3, 1252,
			distTo1, distTo2, distTo3, distTo1252)
	}

	return ret
}
