package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func main() {
	f, err := os.Open("input.txt")
	if err != nil {
		panic(err)
	}
	s := bufio.NewScanner(f)
	total := 0
	out := strings.Builder{}
	for s.Scan() {
		line := s.Text()
		// mseqlen := processLine(line)
		// fmt.Println("sqlen", line, mseqlen)
		// total += mseqlen
		line = strings.TrimSpace(line)
		out.WriteString(line)
	}
	line := out.String()
	fmt.Println(line)
	fmt.Println(processLine(line))
	if s.Err() != nil {
		panic(err)
	}
	fmt.Println(total)
}

func processLine(line string) int {
	mlen := 1
	for ; mlen < len(line); mlen++ {

		// if len(line)%mlen != 0 {
		// 	continue
		// }
		if len(line) == mlen {
			continue
		}

		// ngo := len(line) / mlen
		// fmt.Println("ngo", ngo, "mlen", mlen)
		groups := []string{}
		for i := 0; i < len(line); i += mlen {
			// does not divide perfectly
			if i+mlen >= len(line) {
				groups = append(groups, line[i:])
				break
			}
			groups = append(groups, line[i:i+mlen])
		}

		// fmt.Println("groups", groups, ngo)

		// o??v???y?
		// o??
		// v??
		// ?y?

		valid := true
		for i := range mlen {
			var distinctChar byte
			foundTwoDistinct := false
			for _, currentGroup := range groups {

				if i >= len(currentGroup) {
					continue
				}

				if currentGroup[i] == '?' {
					continue
				}

				if distinctChar == 0 {
					distinctChar = currentGroup[i]
					continue
				}
				if currentGroup[i] != distinctChar {
					foundTwoDistinct = true
					break
				}
			}
			if foundTwoDistinct {
				valid = false
				break
			}
		}
		if valid {
			return mlen
		}

	}
	return mlen
}
