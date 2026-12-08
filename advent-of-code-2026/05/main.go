package main

import (
	"fmt"
	"os"
	"slices"
	"strconv"
	"strings"
)

func main() {
	lineb, err := os.ReadFile("input.txt")
	if err != nil {
		panic(err)
	}

	line := string(lineb)
	line = strings.TrimSpace(line)

	instructions := strings.Split(line, " ")
	for idx := range instructions {
		instructions[idx] = instructions[idx][1 : len(instructions[idx])-1]
	}
	fmt.Println(instructions)

	results := make(map[int]struct{})

	total2 := 0
	for _, instr := range generate(instructions) {
		results[evaluate(instr)] = struct{}{}
		// total2 += evaluate(instr)
	}

	total := 0
	for k := range results {
		total += k
	}
	fmt.Println(total, total2)

	nums := map[int]struct{}{
		0: {},
	}
	keepGenerating(nums, instructions)
	fmt.Println("len", len(nums))

	total = 0
	for k := range nums {
		total += k
	}
	fmt.Println(total)

}

func keepGenerating(nums map[int]struct{}, instructions []string) {
	for {
		next := map[int]struct{}{}
		for n := range nums {
			for _, instr := range instructions {
				startn := n
				if instr == "bksp" {
					startn = startn / 10
				} else if instr == "oct" {
					s := fmt.Sprintf("%o", startn)
					var perr error
					var n int
					n, perr = strconv.Atoi(s)
					if perr != nil {
						panic(perr)
					}
					if n < 10000 {
						startn = n
					}
				} else if instr[0] == '/' {
					startn = startn / int(instr[1]-'0')
				} else if instr[0] == '*' {
					if startn*int(instr[1]-'0') < 10000 {
						startn = startn * int(instr[1]-'0')
					}
				} else if len(instr) >= 3 {
					// fmt.Println("what is the length of this shit", len(instr))

					if instr[0] == '0' && startn == 0 {
						startn = int(instr[3] - '0')
					} else {
						n := 0
						p := 1
						old := startn
						for old > 0 {
							d := old % 10
							if d == int(instr[0]-'0') {
								d = int(instr[3] - '0')
							}
							n = p*d + n
							p = p * 10
							old = old / 10
						}
						// fmt.Println("what the fuck", startn, n)
						if n < 10000 {
							startn = n
						}
					}

				} else {
					if startn*10+int(instr[0]-'0') < 10000 {
						startn = startn*10 + int(instr[0]-'0')
					}
				}
				next[startn] = struct{}{}
			}
		}
		origlen := len(nums)
		for k := range next {
			nums[k] = struct{}{}
		}
		if len(nums) == origlen {
			return
		}
	}
}

func evaluate(instrs []string) int {
	if len(instrs) == 0 {
		return 0
	}
	if len(instrs) == 1 {
		if len(instrs[0]) > 1 {
			return 0
		}
		return int(instrs[0][0] - '0')
	}

	// startn, err := strconv.Atoi(instrs[0])
	// if err != nil {
	// 	return 0
	// }

	// [0->2] [bksp] [4] [oct] [1->9] [/2] [*8] [*5] [9]
	startn := 0
	for i := 0; i < len(instrs); i++ {

		if instrs[i] == "bksp" {
			startn = startn / 10
		} else if instrs[i] == "oct" {
			s := fmt.Sprintf("%o", startn)
			var perr error
			var n int
			n, perr = strconv.Atoi(s)
			if perr != nil {
				panic(perr)
			}
			// if n < 10000 {
			startn = n
			// }
		} else if instrs[i][0] == '/' {
			startn = startn / int(instrs[i][1]-'0')
		} else if instrs[i][0] == '*' {
			// if startn*int(instrs[i][1]-'0') < 10000 {
			startn = startn * int(instrs[i][1]-'0')
			// }
		} else if len(instrs[i]) >= 3 {
			// fmt.Println("what is the length of this shit", len(instrs[i]))

			if instrs[i][0] == '0' && startn == 0 {
				startn = int(instrs[i][3] - '0')
			} else {
				n := 0
				p := 1
				old := startn
				for old > 0 {
					d := old % 10
					if d == int(instrs[i][0]-'0') {
						d = int(instrs[i][3] - '0')
					}
					n = p*d + n
					p = p * 10
					old = old / 10
				}
				// fmt.Println("what the fuck", startn, n)
				// if n < 10000 {?
				startn = n
				// }??
			}

		} else {
			// if startn*10+int(instrs[i][0]-'0') < 10000 {
			startn = startn*10 + int(instrs[i][0]-'0')
			// }
		}
	}

	fmt.Println("instr", instrs, startn)
	return startn
}

func generate(vals []string) [][]string {
	return generateh(vals, []string{}, 3)
}

func generateh(vals []string, curr []string, size int) [][]string {

	if len(curr) > size {
		return [][]string{}
	}

	out := [][]string{}
	if len(curr) <= size {
		out = append(out, slices.Clone(curr))
	}

	for _, val := range vals {
		// if slices.Contains(curr, val) {
		// continue
		// }

		curr = append(curr, val)
		sol := generateh(vals, curr, size)
		curr = curr[:len(curr)-1]

		for _, s := range sol {
			out = append(out, slices.Clone(s))
		}
	}

	return out
}

// [9] [*9] [/2] [1->9] [oct] [bksp]
