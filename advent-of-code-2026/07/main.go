package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type distanceInfo struct {
	label    string
	distance [2]int
}

type nodeInfo struct {
	middles   [][2]string
	distances []distanceInfo
	coords    *[2]int
}

func main() {
	f, err := os.Open("input.txt")
	if err != nil {
		panic(err)
	}

	s := bufio.NewScanner(f)

	graph := make(map[string]nodeInfo)
	for s.Scan() {
		line := s.Text()
		parts := strings.Split(line, " ")
		label := parts[0]
		if label == "" {
			panic("lol")
		}
		if _, ok := graph[label]; !ok {
			graph[label] = nodeInfo{
				middles:   make([][2]string, 0),
				distances: make([]distanceInfo, 0),
				coords:    nil,
			}
		}
		if parts[1] == "is" && parts[2] == "between" {

			v := graph[label]
			v.middles = append(v.middles, [2]string{parts[3], parts[5]})
			graph[label] = v

		} else if parts[1] == "is" && parts[2] == "at" {
			coordsstr := strings.Split(parts[3], ",")
			x1, err := strconv.Atoi(coordsstr[0])
			if err != nil {
				panic(err)
			}
			x2, err := strconv.Atoi(coordsstr[1])
			if err != nil {
				panic(err)
			}

			v := graph[label]
			v.coords = &[2]int{x1, x2}
			graph[label] = v

		} else {
			coordsstr := strings.Split(parts[2], ",")
			x1, err := strconv.Atoi(coordsstr[0])
			if err != nil {
				panic(err)
			}
			x2, err := strconv.Atoi(coordsstr[1])
			if err != nil {
				panic(err)
			}

			v := graph[label]
			v.distances = append(v.distances, distanceInfo{
				label:    parts[4],
				distance: [2]int{x1, x2},
			})
			graph[label] = v
		}
	}
	if err := s.Err(); err != nil {
		panic(err)
	}

	for n, ni := range graph {
		for _, dinfo := range ni.distances {
			existingd := graph[dinfo.label].distances
			existingd = append(existingd, distanceInfo{
				label:    n,
				distance: [2]int{-dinfo.distance[0], -dinfo.distance[1]},
			})
			v := graph[dinfo.label]
			v.distances = existingd
			graph[dinfo.label] = v
		}
	}

	// fmt.Println(graph)
	// fmt.Println(figureCoordinates(graph, "SHOVEL"))

	// maybe: handle nodes missing from input.

	// fmt.Println(graph[""])
	// for k, v := range graph {
	// 	fmt.Println(k, v)
	// }

	//QJWK
	// fmt.Println(graph["X"])
	// QGF

	// for k, v := range graph {
	// 	fmt.Println(k, v)
	// }

	fmt.Println("figure", figureCoordinates(graph, "GDKSGJ", map[string]*[2]int{}))

	// fmt.Println(graph)
	// fmt.Println("lool", graph["WQMJCP"])
	// fmt.Println("lool", graph["QMQ"])
	// fmt.Println("lool", graph["SCH"])

	// fmt.Println("GDKSGJ", graph["GDKSGJ"])
	// fmt.Println("D", graph["D"])
	// fmt.Println("QJWK", graph["QJWK"])
	// fmt.Println("KFN", graph["KFN"])
	// fmt.Println("QGF", graph["QGF"])
}

func figureCoordinates(graph map[string]nodeInfo, node string, visited map[string]*[2]int) *[2]int {

	if _, ok := visited[node]; ok {
		return visited[node]
	}
	visited[node] = graph[node].coords

	fmt.Println("node", node, graph[node])
	v := graph[node]
	if v.coords != nil {
		return v.coords
	}

	if len(v.distances) != 0 {
		for _, dist := range v.distances {

			coords := figureCoordinates(graph, dist.label, visited)
			if coords == nil {
				continue
			}
			return &[2]int{(*coords)[0] + dist.distance[0], (*coords)[1] + dist.distance[1]}
		}
	}

	if len(v.middles) != 0 {
		for _, m := range v.middles {
			s1 := figureCoordinates(graph, m[0], visited)
			s2 := figureCoordinates(graph, m[1], visited)

			if s1 == nil && s2 == nil {
				continue
			}

			if s1 != nil && s2 != nil {
				return &[2]int{(*s1)[0] + (*s2)[0], (*s1)[1] + (*s2)[1]}
			}

			if s1 != nil {
				return s1
			}
		}
	}

	return nil
	// return [2]int{}
}
