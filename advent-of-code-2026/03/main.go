package main

import (
	"bufio"
	"fmt"
	"os"
	"slices"
)

func main() {
	f, err := os.Open("input.txt")
	if err != nil {
		panic(err)
	}

	s := bufio.NewScanner(f)
	hashtags := make(map[[2]int]struct{})

	rows := -1
	for s.Scan() {
		rows += 1
		line := s.Text()

		for col := range len(line) {
			if line[col] == '#' {
				if rows < 0 && col < 0 {
					panic("wtf")
				}
				hashtags[[2]int{rows, col}] = struct{}{}
			}
		}
		fmt.Println(rows)
	}

	if s.Err() != nil {
		panic(err)
	}

	cols := rows
	fmt.Println(rows, cols)
	total := 0
	for r := range rows {
		for c := range cols {
			if _, ok := hashtags[[2]int{r, c}]; ok {
				//
				x1, y1 := r, c
				for y2 := y1 + 1; y2 <= cols; y2++ {

					x2 := x1 + (y2 - y1)

					_, ok1 := hashtags[[2]int{x1, y2}]
					_, ok2 := hashtags[[2]int{x2, y1}]
					_, ok3 := hashtags[[2]int{x2, y2}]

					if ok1 && ok2 && ok3 {
						if x1 < 0 || x2 < 0 || y1 < 0 || y2 < 0 {
							panic("wtf" + fmt.Sprintf("%d %d %d %d", x1, x2, y1, y2) + fmt.Sprintf("%v %v %v", ok1, ok2, ok3))
						}
						total += 1
					}
				}

				for nr := r + 2; nr <= rows; nr += 2 {
					d := (nr - r) / 2
					x1, y1 := r, c

					_, ok1 := hashtags[[2]int{x1 + d, y1 + d}]
					_, ok2 := hashtags[[2]int{x1 - d, y1 + d}]
					_, ok3 := hashtags[[2]int{x1 + 2*d, y1}]
					if ok1 && ok2 && ok3 {
						// if x1 < 0 || x2 < 0 || y1 < 0 || y2 < 0 {
						// 	panic("wtf" + fmt.Sprintf("%d %d %d %d", x1, x2, y1, y2) + fmt.Sprintf("%v %v %v", ok1, ok2, ok3))
						// }
						total += 1
						fmt.Println("hell yea", x1, d)
					}
				}
			}
		}
	}

	cols = rows
	total = 0

	hashtagsl := [][2]int{}
	for k := range hashtags {
		hashtagsl = append(hashtagsl, k)
	}
	slices.SortFunc(hashtagsl, func(x, y [2]int) int {
		if x[0]-y[0] == 0 {
			return x[1] - y[1]
		}
		return x[0] - y[0]
	})

	fmt.Println(hashtagsl)

	squares := make(map[[4][2]int]struct{})
	for i := 0; i < len(hashtagsl); i++ {
		for j := 0; j < len(hashtagsl); j++ {
			if i == j {
				continue
			}
			x1, y1 := hashtagsl[i][0], hashtagsl[i][1]
			x2, y2 := hashtagsl[j][0], hashtagsl[j][1]

			d := x2 - x1 // down
			e := y2 - y1 // right

			x3, y3 := x2+e, y2-d
			x4, y4 := x3-d, y3-e

			_, ok1 := hashtags[[2]int{x3, y3}]
			_, ok2 := hashtags[[2]int{x4, y4}]
			if ok1 && ok2 {
				total += 1
				nums := [][2]int{
					{x1, y1},
					{x2, y2},
					{x3, y3},
					{x4, y4},
				}
				slices.SortFunc(nums, func(x, y [2]int) int {
					if x[0]-y[0] == 0 {
						return x[1] - y[1]
					}
					return x[0] - y[0]
				})
				squares[[4][2]int{
					nums[0],
					nums[1],
					nums[2],
					nums[3],
				}] = struct{}{}
			}

		}
	}

	// fmt.Println(float64(x)-float64(int(x)) == 0)
	fmt.Println(total, total/2, total/4)

}
