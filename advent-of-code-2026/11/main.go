package main

import (
	"bufio"
	"fmt"
	"log"
	"math"
	"os"
	"runtime/pprof"
	"slices"
	"strconv"
	"strings"
)

func main() {

	// f2, err := os.Open("ans.txt")
	// if err != nil {
	// 	panic(err)
	// }

	// ns := []int{}
	// b2 := bufio.NewScanner(f2)
	// for b2.Scan() {
	// 	l := b2.Text()
	// 	no, _ := strconv.Atoi(strings.TrimSpace(l))
	// 	ns = append(ns, no)
	// }
	// for i := range 20 {
	// 	fmt.Println(ns[i], ns[len(ns)-i-1], "->", ns[i]+ns[len(ns)-i-1])
	// }

	// fmt.Println(intersect(&interval{100, 105}, &interval{94, 100}))
	// fmt.Println(intersect(&interval{100, 105}, &interval{102, 106}))
	// fmt.Printf("%+v\n", union(&interval{100, 105}, &interval{94, 99}))
	// fmt.Printf("%+v\n", union(&interval{100, 105}, &interval{94, 100}))
	// fmt.Printf("%+v\n", union(&interval{100, 105}, &interval{102, 103}))
	// fmt.Printf("%+v\n", union(&interval{100, 105}, &interval{105, 107}))
	// fmt.Printf("%+v\n", union(&interval{100, 105}, &interval{106, 107}))
	// fmt.Printf("%+v\n", union(&interval{100, 105}, &interval{107, 107}))
	// fmt.Printf("%+v\n", unionall([]*interval{{100, 103}, {104, 106}, {93, 99}}))
	// os.Exit(0)

	f, err := os.Open("input.txt")
	if err != nil {
		panic(err)
	}

	s := bufio.NewScanner(f)
	instructions := [][]string{}
	for s.Scan() {
		line := s.Text()

		parts := strings.Split(line, " ")
		parts = parts[2:]

		instructions = append(instructions, slices.Clone(parts))
	}

	if err := s.Err(); err != nil {
		panic(err)
	}

	f2, err := os.Create("cpu.pprof")
	if err != nil {
		log.Fatal("could not create CPU profile: ", err)
	}
	defer f2.Close() // error handling omitted for example
	if err := pprof.StartCPUProfile(f2); err != nil {
		log.Fatal("could not start CPU profile: ", err)
	}
	defer pprof.StopCPUProfile()

	// for i := 6107511083749 - 1000000; i < 6107511083749+1000000; i++ {
	// acc := part1(i, instructions)
	// fmt.Println(acc)
	// }
	// fmt.Println(whatGivesMeThatInterval(interval{
	// 	left: 1990,
	// 	len:  5,
	// }, instructions[len(instructions)-1]))

	// resmap := make(map[int]struct{})
	// cache := make(map[[2]int]struct{})
	// findAcc(1031, instructions, resmap, cache)
	// findAcc(2026, instructions, resmap, cache)
	// fmt.Print(resmap)
	q := findAccBfs(2026, instructions)
	// fmt.Println("len", len(q))
	finaltotal := 0
	for _, el := range q {
		// fmt.Println(el)
		finaltotal += el.right - el.left + 1
	}
	fmt.Println("finaltotal", finaltotal)
}

func part1(acc int, instructions [][]string) int {
	for i := range instructions {
		parts := instructions[i]
		switch len(parts) {
		case 3:
			t1, op, t2 := parts[0], parts[1], parts[2]
			var t1v, t2v int
			var perr error
			// fmt.Println(t1, op, t2, q1, op, q2)

			if t1 == "acc" {
				t1v = acc
				t2v, perr = strconv.Atoi(t2)
				if perr != nil {
					panic(perr)
				}
			} else {
				t2v = acc
				t1v, perr = strconv.Atoi(t1)
				if perr != nil {
					panic(perr)
				}
			}

			if op == "+" {
				acc = t1v + t2v
			} else {
				acc = t1v - t2v
			}

		case 7:
			t1, op, t2 := parts[0], parts[1], parts[2]
			var t1v, t2v int
			var perr error

			q1, op2, q2 := parts[4], parts[5], parts[6]
			var q1v, q2v int
			// fmt.Println(t1, op, t2, q1, op, q2)

			if t1 == "acc" {
				t1v = acc
				t2v, perr = strconv.Atoi(t2)
				if perr != nil {
					panic(perr)
				}
			} else {
				t2v = acc
				t1v, perr = strconv.Atoi(t1)
				if perr != nil {
					panic(perr)
				}
			}

			if q1 == "acc" {
				q1v = acc
				q2v, perr = strconv.Atoi(q2)
				if perr != nil {
					panic(perr)
				}
			} else {
				q2v = acc
				q1v, perr = strconv.Atoi(q1)
				if perr != nil {
					panic(perr)
				}
			}

			shouldEval := op2 == "<" && q1v < q2v ||
				op2 == ">" && q1v > q2v
			if !shouldEval {
				continue
			}
			if op == "+" {
				acc = t1v + t2v
			} else {
				acc = t1v - t2v
			}

		default:
			panic("not happening")
		}
	}
	return acc
}

func findAcc(res int, instructions [][]string, resmap map[int]struct{}, cache map[[2]int]struct{}) {

	if _, ok := cache[[2]int{res, len(instructions)}]; ok {
		fmt.Println("used cache for", res, len(instructions))
		return
	}
	cache[[2]int{res, len(instructions)}] = struct{}{}
	// fmt.Println("len cache", len(cache))

	if len(instructions) == 0 {
		fmt.Println("found lol", res)
		resmap[res] = struct{}{}
		return
	}

	last := instructions[len(instructions)-1]
	newInstructions := instructions[:len(instructions)-1]
	// fmt.Println("res", res, last)

	if len(last) == 3 {
		var acc int
		t1, op, t2 := last[0], last[1], last[2]
		var t1v, t2v int
		var perr error
		// fmt.Println(t1, op, t2, q1, op, q2)

		// res = acc + 10
		// res = acc - 10
		//
		// res = 10 + acc
		// res = 10 - acc
		if t1 == "acc" {
			t2v, perr = strconv.Atoi(t2)
			if perr != nil {
				panic(perr)
			}
			if op == "+" {
				acc = res - t2v
			} else {
				acc = res + t2v
			}
		} else {
			t1v, perr = strconv.Atoi(t1)
			if perr != nil {
				panic(perr)
			}
			if op == "+" {
				acc = res - t1v
			} else {
				acc = t1v - res
			}
		}
		findAcc(acc, newInstructions, resmap, cache)
	}

	if len(last) == 7 {
		var acc int
		t1, op, t2 := last[0], last[1], last[2]
		var t1v, t2v int
		var perr error

		q1, op2, q2 := last[4], last[5], last[6]
		var q1v, q2v int

		// res = acc + 10 -> acc = res - 10
		// res = acc - 10 -> acc = res + 10
		//
		// res = 10 + acc -> acc = res - 10
		// res = 10 - acc -> acc = 10 - res
		//
		//
		// res = acc + 12 if acc < 15
		// potential previous acc:
		//
		// acc - 12 assuming acc - 12 < 15
		// acc assuming acc >= 15

		if t1 == "acc" {
			t2v, perr = strconv.Atoi(t2)
			if perr != nil {
				panic(perr)
			}

			// old acc
			if op == "+" {
				acc = res - t2v
			} else {
				acc = res + t2v
			}

		} else {
			t1v, perr = strconv.Atoi(t1)
			if perr != nil {
				panic(perr)
			}
			if op == "+" {
				acc = res - t1v
			} else {
				acc = t1v - res
			}
		}

		// check evaluation for old acc

		// res = curr acc
		// old -> expr value

		// res = acc + 12 if acc < 15
		//
		// potential previous acc:
		//
		// res - 12 assuming res - 12 < 15
		// res assuming res >= 15

		// acc = res - 12
		// fmt.Println("checking for res and acc", res, acc)
		if q1 == "acc" {
			q1v = acc
			q2v, perr = strconv.Atoi(q2)
			if perr != nil {
				panic(perr)
			}
		} else {
			q2v = acc
			q1v, perr = strconv.Atoi(q1)
			if perr != nil {
				panic(perr)
			}
		}
		shouldEvalForOld := op2 == "<" && q1v < q2v ||
			op2 == ">" && q1v > q2v

		if q1 == "acc" {
			q1v = res
			q2v, perr = strconv.Atoi(q2)
			if perr != nil {
				panic(perr)
			}
		} else {
			q2v = res
			q1v, perr = strconv.Atoi(q1)
			if perr != nil {
				panic(perr)
			}
		}
		shouldEvalForExisting := op2 == "<" && q1v >= q2v ||
			op2 == ">" && q1v <= q2v

		if shouldEvalForExisting && shouldEvalForOld {
			// fmt.Println("branched at res", res, len(instructions))
		}

		if shouldEvalForOld {
			findAcc(acc, newInstructions, resmap, cache)
		}

		if shouldEvalForExisting {
			findAcc(res, newInstructions, resmap, cache)
		}

	}

}

func findAccBfs(res int, instructions [][]string) []*interval {

	if len(instructions) == 0 {
		return nil
	}

	curr := len(instructions)
	q := []*interval{
		{left: res, right: res},
	}

	for curr > 0 {
		curr--
		last := instructions[curr]

		newq := []*interval{}
		for _, resi := range q {
			i := whichIntervalsEndUpInTargetInterval(last, resi)
			// fmt.Println("transformation", resi, i, last)
			newq = append(newq, i...)
		}

		slices.SortFunc(newq, func(x, y *interval) int {
			return x.left - y.left
		})
		all := unionall(newq)
		fmt.Println(len(all), last)

		q = all
	}

	return q
}

type interval struct {
	left  int
	right int
}

func (i *interval) String() string {
	if i == nil {
		return "[]"
	}
	return fmt.Sprintf("[%d,%d]", i.left, i.right)
}

// i1
// [] ... []
// [   [  ]    ]

func copyInterval(i1 *interval) *interval {
	if i1 == nil {
		return nil
	}
	return &interval{
		left:  i1.left,
		right: i1.right,
	}
}

func intersect(ii1, ii2 *interval) *interval {

	i1 := copyInterval(ii1)
	i2 := copyInterval(ii2)

	// fmt.Println("intersecting", i1, i2)

	var res *interval

	if i1 == nil || i2 == nil {
		return nil
	}

	if i1.left > i2.left {
		i1, i2 = i2, i1
	}

	// fmt.Println("sorted", i1, i2)

	// [ ] ... [ ]
	if i2.left > i1.right {
		res = nil
	} else {
		res = &interval{left: i2.left, right: min(i1.right, i2.right)}
	}

	// i1  i2 i1   i2
	// [   [  ]    ]
	// fmt.Println("res", res)
	return res
}

func union(ii1, ii2 *interval) []*interval {

	i1 := copyInterval(ii1)
	i2 := copyInterval(ii2)

	// fmt.Println("union", i1, i2)

	var res []*interval

	if i1 == nil && i2 == nil {
		return []*interval{}
	} else if i1 == nil && i2 != nil {
		res = []*interval{i2}
	} else if i1 != nil && i2 == nil {
		res = []*interval{i1}
	} else {
		if i1.left > i2.left {
			i1, i2 = i2, i1
		}
		if i2.left > i1.right+1 {
			res = []*interval{i1, i2}
		} else {
			res = []*interval{{left: min(i1.left, i2.left), right: max(i1.right, i2.right)}}
		}
	}
	// fmt.Println("res", res)

	return res
}

func unionall(ii []*interval) []*interval {

	i := make([]*interval, 0, len(ii))
	for _, intv := range ii {
		i = append(i, copyInterval(intv))
	}
	var ret []*interval

	// fmt.Println("unionall", i)
	if len(i) < 2 {
		return i
	}

	i1 := i[0]
	i2 := i[1]

	// fully distinct
	u := union(i1, i2)
	if len(u) == 2 {
		right := unionall(i[1:])
		ret = append([]*interval{i1}, right...)

	} else {
		next := append(u, i[2:]...)
		ret = unionall(next)
	}

	// fmt.Println("unionall", ii, "->", ret)
	return ret

}

func increaseleft(i *interval, v int) {
	if i.left != math.MinInt {
		i.left += v
	}
}

func increaseright(i *interval, v int) {
	if i.right != math.MinInt {
		i.right += v
	}
}

func increase(i *interval, v int) {
	increaseleft(i, v)
	increaseright(i, v)
}

func flip(i *interval) {
	var l, r int
	if i.left != math.MinInt {
		r = -i.left
	} else {
		r = math.MaxInt
	}
	if i.right != math.MaxInt {
		l = -i.right
	} else {
		l = math.MinInt
	}
	i.left = l
	i.right = r
}

func whichIntervalsEndUpInTargetInterval(instruction []string, target *interval) []*interval {
	// fmt.Println("whichIntervalsEndUpInTargetInterval", instruction)
	if len(instruction) == 3 {
		t1, op, t2 := instruction[0], instruction[1], instruction[2]
		var t1v, t2v int
		var perr error

		ret := &interval{
			left:  target.left,
			right: target.right,
		}

		if t1 == "acc" {
			t2v, perr = strconv.Atoi(t2)
			if perr != nil {
				panic(perr)
			}
			if op == "+" {
				increase(ret, -t2v)
			} else {
				increase(ret, t2v)
			}
		} else {
			t1v, perr = strconv.Atoi(t1)
			if perr != nil {
				panic(perr)
			}
			if op == "+" {
				increase(ret, -t1v)
			} else {
				flip(ret)
				increase(ret, t1v)
			}
		}
		return []*interval{ret}
	}

	if len(instruction) != 7 {
		panic("non")

	}
	t1, op, t2 := instruction[0], instruction[1], instruction[2]

	_, op2, q2 := instruction[4], instruction[5], instruction[6]
	var q2v int

	q2v, err := strconv.Atoi(q2)
	if err != nil {
		panic(err)
	}

	var offset int
	var perr error
	if t1 == "acc" {
		offset, perr = strconv.Atoi(t2)
		if perr != nil {
			panic("perr")
		}
	} else {
		offset, perr = strconv.Atoi(t1)
		if perr != nil {
			panic("perr")
		}
	}

	// [480, 600]

	// acc = acc + 48 if acc < 460
	// -inf, 459] -> -inf, 507]  int: 480, 507 -> [432, 459]
	// [460, inf) -> [460, inf) -> [480, 600]
	if op == "+" && op2 == "<" {
		// fmt.Println("aaa", q2v, offset, target)
		src1 := &interval{
			left:  math.MinInt,
			right: q2v - 1 + offset,
		}
		src2 := &interval{
			left:  q2v,
			right: math.MaxInt,
		}

		int1 := intersect(src1, target)
		// fmt.Println("aaa2", int1)
		if int1 != nil {
			increase(int1, -offset)
		}
		int2 := intersect(src2, target)
		return union(int1, int2)
	}

	// acc = acc + 48 if acc > 460
	// -inf, 460] -> -inf, 460]  int: 480, 507 -> [432, 459]
	// [461, inf) -> [509, inf)
	if op == "+" && op2 == ">" {
		src1 := &interval{
			left:  math.MinInt,
			right: q2v,
		}
		src2 := &interval{
			left:  q2v + 1 + offset,
			right: math.MaxInt,
		}

		int1 := intersect(src1, target)
		int2 := intersect(src2, target)
		// fmt.Println("INT2 AFTER INTERSECT", int2)
		if int2 != nil {
			increase(int2, -offset)
		}
		// fmt.Println("INT2  FINAL", int2)

		return union(int1, int2)
	}

	//

	// acc = acc - 48 if acc < 460
	// -inf, 459] -> -inf, 411]  int: 480, 507 -> [432, 459]
	// [460, inf) -> [460, inf) -> [480, 600]
	if t1 == "acc" && op == "-" && op2 == "<" {
		src1 := &interval{
			left:  math.MinInt,
			right: q2v - 1 - offset,
		}
		src2 := &interval{
			left:  q2v,
			right: math.MaxInt,
		}

		int1 := intersect(src1, target)
		if int1 != nil {
			increase(int1, offset)
		}
		int2 := intersect(src2, target)
		return union(int1, int2)
	}

	// acc = acc - 48 if acc > 460
	// -inf, 460] -> -inf, 460]  int: 480, 507 -> [432, 459]
	// [461, inf) -> [509, inf)
	if t1 == "acc" && op == "-" && op2 == ">" {
		src1 := &interval{
			left:  math.MinInt,
			right: q2v,
		}
		src2 := &interval{
			left:  q2v + 1 - offset,
			right: math.MaxInt,
		}

		int1 := intersect(src1, target)
		int2 := intersect(src2, target)
		if int2 != nil {
			increase(int2, offset)
		}
		return union(int1, int2)
	}

	// acc =  48 - acc if acc < 460
	// -inf, 459] -> [-411, inf)  int: 480, 600 -> [-432,...]
	// [460, inf) -> [460, inf) -> [480, 600]
	if t2 == "acc" && op == "-" && op2 == "<" {
		//
		src1 := &interval{
			left:  offset - (q2v - 1),
			right: math.MaxInt,
		}
		src2 := &interval{
			left:  q2v,
			right: math.MaxInt,
		}

		int1 := intersect(src1, target)
		if int1 != nil {
			int1 = &interval{left: -int1.right + offset, right: -int1.left + offset}
		}
		int2 := intersect(src2, target)
		return union(int1, int2)
	}

	// acc = 48 - acc if acc > 460
	// -inf, 460] -> -inf, 460]  int: 480, 507 -> [432, 459]
	// [461, inf) -> [-inf, -413]
	if t2 == "acc" && op == "-" && op2 == ">" {
		src1 := &interval{
			left:  math.MinInt,
			right: q2v,
		}
		src2 := &interval{
			left:  math.MinInt,
			right: offset - (q2v - 1),
		}

		int1 := intersect(src1, target)
		int2 := intersect(src2, target)
		if int2 != nil {
			int2 = &interval{left: -int1.right + offset, right: -int1.left + offset}
		}
		return union(int1, int2)
	}

	panic("lovely")

	return nil
}
