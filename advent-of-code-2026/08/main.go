package main

import (
	"fmt"
	"strings"
)

const (
	PASSWORD_LENGTH = 16
	PASSWORD_START  = 100000000000000 + 1279
	// PASSWORD_START = 1279
	SEED = "vgbkdrqc"

	// PASSWORD_LENGTH = 8
	// PASSWORD_START  = 10000
	// SEED            = "abcde"
)

func main() {
	b := &strings.Builder{}
	b2 := &strings.Builder{}
	b.WriteString(SEED)
	b2.WriteString(SEED)
	// i := 0
	// for {
	// 	i += 1
	// 	nextpw(b, i)
	// 	nextpw2(b2, i)

	// 	pw := b.String()
	// 	// pw2 := b2.String()
	// 	if len(pw) > PASSWORD_START+PASSWORD_LENGTH-1 {
	// 		// fmt.Println(pw[PASSWORD_START-1 :c  PASSWORD_START-1+PASSWORD_LENGTH])
	// 		fmt.Println(pw)
	// 		// fmt.Println(pw2)
	// 		break
	// 	}
	// }
	pos := (whichPositions(16, 5))
	for _, p := range pos {
		fmt.Println(p)
	}

	out := strings.Builder{}
	for i := PASSWORD_START - 1; i < PASSWORD_START+PASSWORD_LENGTH-1; i++ {
		out.WriteByte(SEED[computePosition(i)])
	}
	fmt.Println("final", out.String())

}

func nextpw(b *strings.Builder, step int) {
	curr := b.String()
	next := curr[step-1 : step+step-1]

	for idx := len(next) - 1; idx >= 0; idx-- {
		b.WriteByte(next[idx])
	}

}

func nextpw2(b *strings.Builder, step int) {
	curr := b.String()
	next := curr[step-1 : step+step-1]

	for idx := range len(next) {
		b.WriteByte(next[idx])
	}
}

func gauss(n int) int {
	return n * (n + 1) / 2
}

// 0->8
// 1,2->10,9
// 2,3,4->13,12,11
// 3,4,5,6->17,16,15,14
// 4,5,6,7,8->22,21,20,19,18
// 5,6,7,8,9,10->28,27,26,25,24,23
// 6,7,8,9,10,11,12->35,34,33,32,31,30,29
// 7,8,9,10,11,12,13,14->43,42,41,40,39,38,37,36
// 8,9,10,11,12,13,14,15,16->52,51,50,49,48,47,46,45,44
// 9,10,11,12,13,14,15,16,17,18->62,61,60,59,58,57,56,55,54,53

// i: (i, 2i) -> g(i)+LENGTH, g(i+1)-1+LENGTH
//

func computePosition(right int) int {
	g := 0
	if right < len(SEED) {
		return right
	}
	// fmt.Println("right", right)
	for {
		// fmt.Println("staying alive I guess")
		if right >= gauss(g)+len(SEED) && right <= gauss(g+1)+len(SEED)-1 {
			break
		}
		g += 1
	}
	// fmt.Println("found g", g)
	i := g
	cr := gauss(g+1) + len(SEED) - 1
	for i <= 2*g {
		// fmt.Println("cr, i", cr, i)
		if cr == right {
			return computePosition(i)
		}
		i++
		cr--
	}

	panic("should never happen")
}

func whichPositions(n int, length int) []string {
	// cnt := 0
	out := []string{}
	for i := 1; i <= n; i++ {

		left := []string{}
		right := []string{}

		for j := range i {
			left = append(left, fmt.Sprintf("%d", i+j-1))
		}

		for num := gauss(i); num >= gauss(i-1)+1; num-- {
			right = append(right, fmt.Sprintf("%d", num+length-1))
		}
		leftstr := strings.Join(left, ",")
		rightstr := strings.Join(right, ",")
		out = append(out, leftstr+"->"+rightstr)
	}

	return out

}
