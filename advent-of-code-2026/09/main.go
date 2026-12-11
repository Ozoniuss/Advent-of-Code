package main

import (
	"bufio"
	"fmt"
	"os"
	"slices"
	"strings"
)

var (
	all = []byte{'#', '.', '|', '-', 'F', '7', 'L', 'J'}
)

func getBorder(board [][]byte) [][2]int {

	R := len(board) - 2
	C := len(board[0]) - 2

	bclck := [][2]int{}
	for j := 1; j <= C; j++ {
		bclck = append(bclck, [2]int{1, j})
	}
	for i := 2; i <= R; i++ {
		bclck = append(bclck, [2]int{i, C})
	}
	for j := C - 1; j >= 1; j-- {
		bclck = append(bclck, [2]int{R, j})
	}
	for i := R - 1; i >= 2; i-- {
		bclck = append(bclck, [2]int{i, 1})
	}

	return bclck
}

func isBorder(board [][]byte, pos [2]int) bool {
	// with padding
	return pos[0] == 1 || pos[0] == len(board)-2 || pos[1] == 1 || pos[1] == len(board[0])-2
}

func distanceFromSource(board [][]byte, border [][2]int, pos [2]int, source [2]int) int {
	if !isBorder(board, source) {
		panic("src not on border")
	}
	if !isBorder(board, pos) {
		panic("pos not on border")
	}

	spos := -1
	for i := range len(border) {
		if border[i] == source {
			spos = i
			break
		}
	}

	d := 0
	for i := 1; i < len(border); i++ {
		if border[(spos+i)%len(border)] == pos {
			d = i
			break
		}
	}

	return d

}

//# # # #
//#     #
//#     #
//# # # #
// 10,2 -> 10,1 -> 10,0, 9,0, .... ->0,0,  0>0,1

// 36
//

func isValidBorder(board [][]byte, border [][2]int) bool {

	if len(border) == 0 {
		return false
	}

	src := border[0]
	seq1n := 0 // 1, 2, 3, 4
	seq2n := 0 // len(border)-1, len(border)-..
	for i := 1; i < len(border); i++ {
		dist := distanceFromSource(board, border, border[i], src)

		if dist == 0 {
			fmt.Println("sth went wrong", dist, border, seq1n, seq2n, src)
			panic("sth went wrong")
		}

		if dist-seq1n != 1 && dist-seq2n != -1 {
			// fmt.Println(dist, seq1n, seq2n)
			return false
		}

		if dist-seq1n == 1 {
			seq1n = dist
		} else if dist-seq2n == -1 {
			seq2n = dist
		}
	}
	return true
}

type nextCacheVal struct {
	npos   [2]int
	border [][2]int
	length int
}

func main() {

	f, err := os.Open("input.txt")
	if err != nil {
		panic(err)
	}

	board := [][]byte{}
	var pad string

	s := bufio.NewScanner(f)

	for s.Scan() {
		line := s.Text()

		// #. | - F 7  L J
		line = strings.TrimSpace(line)

		if len(board) == 0 {
			pad = strings.Repeat("#", len(line)+2)
			board = append(board, []byte(pad))
		}

		line = "#" + line + "#"

		board = append(board, []byte(line))
	}
	board = append(board, []byte(pad))
	if s.Err() != nil {
		panic(s.Err())
	}

	for _, l := range board {
		fmt.Println(string(l))
	}

	newOptions := -1
	it := 0
	expectedLength := 0
	for newOptions != 0 {
		it += 1
		newOptions = 0
		for i := range len(board) - 2 {
			for j := range len(board[0]) - 2 {
				ii := i + 1
				jj := j + 1

				if board[ii][jj] != '#' {
					expectedLength++
				}

				p := potentialTiles(board, [2]int{ii, jj})
				if len(p) == 1 {
					board[ii][jj] = p[0]
					newOptions += 1
				}
			}
		}
	}

	fmt.Println("board with every tile completed")
	for _, l := range board {
		fmt.Println(string(l))
	}
	scoremap := map[byte]int{
		'|': 2,
		'-': 3,
		'F': 5,
		'7': 7,
		'L': 11,
		'J': 13,
	}
	score := 0
	// score += scoremap[]

	for i := range len(board) - 2 {
		for j := range len(board[0]) - 2 {
			ii := i + 1
			jj := j + 1

			factor := 1 + ii - 1 + 1000*(jj-1)
			score += scoremap[board[ii][jj]] * factor
		}
	}
	fmt.Println("score", score)

	remaining := 0
	for i := range len(board) - 2 {
		for j := range len(board[0]) - 2 {
			ii := i + 1
			jj := j + 1

			if board[ii][jj] == '.' {
				remaining += 1
			}
		}
	}
	fmt.Println("remaining", remaining)

	nextCache := make(map[[2]int]nextCacheVal)
	individualCache := make(map[[2]int]struct{})

	for i := range len(board) - 2 {
		for j := range len(board[0]) - 2 {
			ii := i + 1
			jj := j + 1

			pos := [2]int{ii, jj}
			if _, ok := individualCache[pos]; ok {
				continue
			}
			if _, ok := nextCache[pos]; ok {
				continue
			}
			if board[ii][jj] == '.' || board[ii][jj] == '#' {
				continue
			}

			npos := nextPos(board, [2]int{ii, jj})

			if board[npos[0][0]][npos[0][1]] != '.' && board[npos[1][0]][npos[1][1]] != '.' {
				continue
			}

			if board[npos[0][0]][npos[0][1]] == '.' && board[npos[1][0]][npos[1][1]] == '.' {
				individualCache[[2]int{ii, jj}] = struct{}{}
			}

			if board[npos[0][0]][npos[0][1]] != '.' {
				var borderPoints [][2]int
				if isBorder(board, pos) {
					borderPoints = append(borderPoints, pos)
				}
				curr := npos[0]
				currl := 1
				prev := [2]int{ii, jj}
				for board[curr[0]][curr[1]] != '.' {
					if isBorder(board, curr) {
						borderPoints = append(borderPoints, curr)
					}
					_npos := nextPos(board, curr)
					for _, n := range _npos {
						if n == prev {
							continue
						} else {
							prev = curr
							curr = n
							currl += 1
							break
						}
					}
				}

				// reached a dot
				nextCache[[2]int{ii, jj}] = nextCacheVal{
					npos:   curr,
					border: slices.Clone(borderPoints),
					length: currl,
				}
			}

			if board[npos[1][0]][npos[1][1]] != '.' {
				var borderPoints [][2]int
				if isBorder(board, pos) {
					borderPoints = append(borderPoints, pos)
				}
				curr := npos[1]
				currl := 1

				prev := [2]int{ii, jj}
				for board[curr[0]][curr[1]] != '.' {
					if isBorder(board, curr) {
						borderPoints = append(borderPoints, curr)
					}
					_npos := nextPos(board, curr)
					// fmt.Println("prev 2", prev, "nposcurr", _npos, "curr", curr)
					for _, n := range _npos {
						if n == prev {
							continue
						} else {
							prev = curr
							curr = n
							currl++
							break
						}
					}
				}

				// reached a dot
				nextCache[[2]int{ii, jj}] = nextCacheVal{
					npos:   curr,
					border: slices.Clone(borderPoints),
					length: currl,
				}

			}

		}

	}

	fmt.Println("nc", nextCache)
	for k, n := range nextCache {
		fmt.Println("src, val", k, n.npos)
		fmt.Println("nc.len", n.length)
	}
	// fmt.Println("ic", individualCache)

	isValidBorder(board, nil)
	// max := -1

	for _, l := range board {
		fmt.Println(string(l))
	}

	// fmt.Println(canExploreOnce(board, '7', [2]int{2, 6}, remaining, nextCache, individualCache))

	for {
		// fmt.Println("starting board", iter+1)
		for _, l := range board {
			fmt.Println(string(l))
		}
		origremaining := remaining
		tofill := make(map[[2]int]byte)
		for i := range len(board) - 2 {
			for j := range len(board[0]) - 2 {
				ii := i + 1
				jj := j + 1
				if board[ii][jj] == '.' {
					ps := potentialTiles(board, [2]int{ii, jj})
					fmt.Println("potential tiles", ii, jj, string(ps))
					if ii == 2 && jj == 9 {
						fmt.Println("what?")
						for _, l := range board {
							fmt.Println(string(l))
						}
					}
					if len(ps) == 2 {

						bpy1 := make([][]byte, len(board))
						for x := range len(board) {
							bpy1[x] = make([]byte, len(board[0]))
							for y := range len(board[0]) {
								bpy1[x][y] = board[x][y]
							}
						}
						bpy2 := make([][]byte, len(board))
						for x := range len(board) {
							bpy2[x] = make([]byte, len(board[0]))
							for y := range len(board[0]) {
								bpy2[x][y] = board[x][y]
							}
						}

						if ok := canExploreOnce(bpy1, ps[0], remaining, [2]int{ii, jj}, nextCache, individualCache); ok {
							fmt.Println("aha,", ii, jj, remaining)
							tofill[[2]int{ii, jj}] = ps[1]
						} else if ok := canExploreOnce(bpy2, ps[1], remaining, [2]int{ii, jj}, nextCache, individualCache); ok {
							fmt.Println("aha2,", ii, jj, remaining)
							tofill[[2]int{ii, jj}] = ps[0]
						}
					}
				}
			}
		}

		fmt.Println("tofill", tofill)

		for k, v := range tofill {
			board[k[0]][k[1]] = v
		}
		remaining -= len(tofill)
		clear(tofill)

		// // complete what's possible
		newOptions := -1
		it := 0
		for newOptions != 0 {
			it += 1
			newOptions = 0
			for i := range len(board) - 2 {
				for j := range len(board[0]) - 2 {
					ii := i + 1
					jj := j + 1

					p := potentialTiles(board, [2]int{ii, jj})
					// if ii == 3 && jj == 9 {
					// 	fmt.Println("wtf", p)
					// }
					if len(p) == 1 {
						board[ii][jj] = p[0]
						newOptions += 1
						remaining--
					}
				}
			}
		}
		if origremaining == remaining {
			break
		}

		nextCache = make(map[[2]int]nextCacheVal)
		individualCache = make(map[[2]int]struct{})

		for i := range len(board) - 2 {
			for j := range len(board[0]) - 2 {
				ii := i + 1
				jj := j + 1

				pos := [2]int{ii, jj}
				if _, ok := individualCache[pos]; ok {
					continue
				}
				if _, ok := nextCache[pos]; ok {
					continue
				}
				if board[ii][jj] == '.' || board[ii][jj] == '#' {
					continue
				}

				npos := nextPos(board, [2]int{ii, jj})

				if board[npos[0][0]][npos[0][1]] != '.' && board[npos[1][0]][npos[1][1]] != '.' {
					continue
				}

				if board[npos[0][0]][npos[0][1]] == '.' && board[npos[1][0]][npos[1][1]] == '.' {
					individualCache[[2]int{ii, jj}] = struct{}{}
				}

				if board[npos[0][0]][npos[0][1]] != '.' {
					var borderPoints [][2]int
					if isBorder(board, pos) {
						borderPoints = append(borderPoints, pos)
					}
					curr := npos[0]
					currl := 1
					prev := [2]int{ii, jj}
					for board[curr[0]][curr[1]] != '.' {
						if isBorder(board, curr) {
							borderPoints = append(borderPoints, curr)
						}
						_npos := nextPos(board, curr)
						for _, n := range _npos {
							if n == prev {
								continue
							} else {
								prev = curr
								curr = n
								currl += 1
								break
							}
						}
					}

					// reached a dot
					nextCache[[2]int{ii, jj}] = nextCacheVal{
						npos:   curr,
						border: slices.Clone(borderPoints),
						length: currl,
					}
				}

				if board[npos[1][0]][npos[1][1]] != '.' {
					var borderPoints [][2]int
					if isBorder(board, pos) {
						borderPoints = append(borderPoints, pos)
					}
					curr := npos[1]
					currl := 1

					prev := [2]int{ii, jj}
					for board[curr[0]][curr[1]] != '.' {
						if isBorder(board, curr) {
							borderPoints = append(borderPoints, curr)
						}
						_npos := nextPos(board, curr)
						// fmt.Println("prev 2", prev, "nposcurr", _npos, "curr", curr)
						for _, n := range _npos {
							if n == prev {
								continue
							} else {
								prev = curr
								curr = n
								currl++
								break
							}
						}
					}

					// reached a dot
					nextCache[[2]int{ii, jj}] = nextCacheVal{
						npos:   curr,
						border: slices.Clone(borderPoints),
						length: currl,
					}

				}

			}

		}
		for _, l := range board {
			fmt.Println(string(l))
		}
	}

	// for _, l := range board {
	// 	fmt.Println(string(l))
	// }
	// nc := map[[2]int][2]int{}
	// explore(board, [2]int{3, 13}, remaining, nextCache, individualCache, [][2]int{})
	// fmt.Println("final")
	// for _, l := range board {
	// 	fmt.Println(string(l))
	// }
	// // fmt.Println(nc)
	// fmt.Println(remaining)
	fmt.Println(":(")

	score = 0
	for i := range len(board) - 2 {
		for j := range len(board[0]) - 2 {
			ii := i + 1
			jj := j + 1

			factor := 1 + ii - 1 + 1000*(jj-1)
			score += scoremap[board[ii][jj]] * factor
		}
	}
	fmt.Println("score", score)

}

// F7F-.....7
// |||F..|L..
// ..||FJL-..
// ...LJF-..J
// L..7#L..-7
// F..JF-.F7|
// |F7#L..|||
// |||F...JLJ
// ||||..---7
// LJLJL----J

func canExploreOnce(board [][]byte, tile byte, remaining int, pos [2]int, nextCache map[[2]int]nextCacheVal, individualCache map[[2]int]struct{}) bool {

	if remaining == 1 {
		return false
	}

	fmt.Println("called", pos, tile, remaining)

	if tile != 0 {
		x, y := pos[0], pos[1]
		board[x][y] = tile
	} else {
		potential := potentialTiles(board, pos)

		if len(potential) == 0 {
			return true
		}
		if len(potential) >= 2 {

			return false
		}

		t := potential[0]
		x, y := pos[0], pos[1]
		board[x][y] = t
	}

	for _, npos := range nextPos(board, pos) {
		if _, ok := individualCache[npos]; ok {
			nnpos := nextPos(board, npos)
			for _, n := range nnpos {
				if n == pos {
					continue
				} else {
					if board[n[0]][n[1]] == '.' {
						return canExploreOnce(board, 0, remaining-1, n, nextCache, individualCache)
					}
				}
			}
		} else if ncv, ok := nextCache[npos]; ok {
			nnpos := ncv.npos
			if board[nnpos[0]][nnpos[1]] == '.' {
				return canExploreOnce(board, 0, remaining-1, nnpos, nextCache, individualCache)
			}
		} else {
			if board[npos[0]][npos[1]] == '.' {
				return canExploreOnce(board, 0, remaining-1, npos, nextCache, individualCache)
			}
		}
	}
	fmt.Println("fallback", pos)
	return true

}

// on .
func explore(board [][]byte, pos [2]int, remaining int, nextCache map[[2]int]nextCacheVal, individualCache map[[2]int]struct{}, currentBorder [][2]int) {

	totalAdded := 0
	fmt.Println(remaining, pos)

	if isBorder(board, pos) {
		// fmt.Println("adding dit", pos)
		if !isValidBorder(board, append(currentBorder, pos)) {
			fmt.Println("pruning", pos, currentBorder)
			return
		}
		totalAdded += 1
		currentBorder = append(currentBorder, pos)
	}

	if remaining == 1 {
		fmt.Println("final", pos, currentBorder)
		for _, l := range board {
			fmt.Println(string(l))
		}
		score := 0
		scoremap := map[byte]int{
			'|': 2,
			'-': 3,
			'F': 5,
			'7': 7,
			'L': 11,
			'J': 13,
		}
		for i := range len(board) - 2 {
			for j := range len(board[0]) - 2 {
				ii := i + 1
				jj := j + 1

				factor := 1 + ii - 1 + 1000*(jj-1)
				score += scoremap[board[ii][jj]] * factor
			}
		}

		// score += (1 + pos[0] - 1 + 1000*(pos[1]-1)) * scoremap['|']
		fmt.Println("score", score)
		os.Exit(1)
	}

	potential := potentialTiles(board, pos)

	for _, t := range potential {
		x, y := pos[0], pos[1]
		board[x][y] = t

		// via individual cache
		for _, npos := range nextPos(board, pos) {
			if _, ok := individualCache[npos]; ok {
				nnpos := nextPos(board, npos)
				for _, n := range nnpos {
					if n == pos {
						continue
					} else {
						if board[n[0]][n[1]] == '.' {
							if isBorder(board, npos) {
								currentBorder = append(currentBorder, npos)
							}
							explore(board, n, remaining-1, nextCache, individualCache, currentBorder)
							if isBorder(board, n) {
								currentBorder = currentBorder[:len(currentBorder)-1]
							}
						}

					}
				}
			} else if ncv, ok := nextCache[npos]; ok {
				nnpos := ncv.npos
				if board[nnpos[0]][nnpos[1]] == '.' {
					currentBorder = append(currentBorder, ncv.border...)
					explore(board, nnpos, remaining-1, nextCache, individualCache, currentBorder)
					currentBorder = currentBorder[:len(currentBorder)-len(ncv.border)]
				}
			} else {
				if board[npos[0]][npos[1]] == '.' {
					explore(board, npos, remaining-1, nextCache, individualCache, currentBorder)
				}
			}
		}
		board[x][y] = '.'
	}

	if totalAdded == 1 {
		currentBorder = currentBorder[:len(currentBorder)-1]
	}
}

// func exploreOnce(board [][]byte, pos [2]int, remaining int, nextCache map[[2]int]nextCacheVal, individualCache map[[2]int]struct{}) {

// 	fmt.Println(remaining, pos)

// 	if remaining == 1 {
// 		fmt.Println("final", pos)
// 		for _, l := range board {
// 			fmt.Println(string(l))
// 		}
// 		score := 0
// 		scoremap := map[byte]int{
// 			'|': 2,
// 			'-': 3,
// 			'F': 5,
// 			'7': 7,
// 			'L': 11,
// 			'J': 13,
// 		}
// 		for i := range len(board) - 2 {
// 			for j := range len(board[0]) - 2 {
// 				ii := i + 1
// 				jj := j + 1

// 				factor := 1 + ii - 1 + 1000*(jj-1)
// 				score += scoremap[board[ii][jj]] * factor
// 			}
// 		}

// 		// score += (1 + pos[0] - 1 + 1000*(pos[1]-1)) * scoremap['|']
// 		fmt.Println("score", score)
// 		os.Exit(1)
// 	}

// 	potential := potentialTiles(board, pos)

// 	for _, t := range potential {
// 		x, y := pos[0], pos[1]
// 		board[x][y] = t

// 		// via individual cache
// 		for _, npos := range nextPos(board, pos) {
// 			if _, ok := individualCache[npos]; ok {
// 				nnpos := nextPos(board, npos)
// 				for _, n := range nnpos {
// 					if n == pos {
// 						continue
// 					} else {
// 						if board[n[0]][n[1]] == '.' {
// 							exploreOnce(board, n, remaining-1, nextCache, individualCache)
// 						}

// 					}
// 				}
// 			} else if ncv, ok := nextCache[npos]; ok {
// 				nnpos := ncv.npos
// 				if board[nnpos[0]][nnpos[1]] == '.' {
// 					exploreOnce(board, nnpos, remaining-1, nextCache, individualCache)
// 				}
// 			} else {
// 				if board[npos[0]][npos[1]] == '.' {
// 					exploreOnce(board, npos, remaining-1, nextCache, individualCache)
// 				}
// 			}
// 		}
// 		board[x][y] = '.'
// 	}

// }

func nextPos(board [][]byte, pos [2]int) [2][2]int {
	tile := board[pos[0]][pos[1]]
	var offset [2][2]int
	switch tile {
	case '-':
		offset = [2][2]int{{0, 1}, {0, -1}}
	case '|':
		offset = [2][2]int{{-1, 0}, {1, 0}}
	case 'F':
		offset = [2][2]int{{0, 1}, {1, 0}}
	case 'J':
		offset = [2][2]int{{-1, 0}, {0, -1}}
	case 'L':
		offset = [2][2]int{{-1, 0}, {0, 1}}
	case '7':
		offset = [2][2]int{{1, 0}, {0, -1}}
	default:
		fmt.Printf("%v%c\n", offset, tile)
		panic("lol")
	}

	return [2][2]int{
		{pos[0] + offset[0][0], pos[1] + offset[0][1]},
		{pos[0] + offset[1][0], pos[1] + offset[1][1]},
	}
}

func potentialTiles(board [][]byte, pos [2]int) []byte {

	// if pos == [2]int{3, 2} {
	// 	for _, l := range board {
	// 		fmt.Println(string(l))
	// 	}
	// }

	x, y := pos[0], pos[1]
	if board[x][y] != '.' {
		return nil
	}

	left := board[x][y-1]
	right := board[x][y+1]
	up := board[x-1][y]
	down := board[x+1][y]

	options := []byte{}
	pup, pright, pdown, pleft := getAllPossible()
	for _, possible := range []byte{'|', 'F', 'J', 'L', '7', '-'} {
		// fmt.Println(possible, pup, pright, pdown, pleft)
		ok1 := slices.Contains(pup[possible], up)
		ok2 := slices.Contains(pright[possible], right)
		ok3 := slices.Contains(pdown[possible], down)
		ok4 := slices.Contains(pleft[possible], left)
		// fmt.Println("ok1", "ok2", "ok3", "ok4", ok1, ok2, ok3, ok4)
		if ok1 && ok2 && ok3 && ok4 {
			options = append(options, possible)
		}
	}

	return options
}

// var possibleUp := make(map[byte][]byte)
// possibleUp['|'] = []byte{'|', 'F', '7', '.'}
// possibleUp['-'] = []byte{'L', 'J', '-', '#', '.'}
// possibleUp['F'] = []byte{'L', 'J', '-', '#', '.'}
// possibleUp['J'] = []byte{'|', 'F', '7', '.'}
// possibleUp['7'] = []byte{'L', 'J', '-', '#', '.'}
// possibleUp['L'] = []byte{'|', 'F', '7', '.'}

// possibleDown := make(map[byte][]byte)
// possibleDown['|'] = []byte{'|', 'J', 'L', '.'}
// possibleDown['-'] = []byte{'-', '7', 'F', '#', '.'}
// possibleDown['F'] = []byte{'|', 'J', 'L', '.'}
// possibleDown['J'] = []byte{'-', '7', 'F', '#', '.'}
// possibleDown['7'] = []byte{'|', 'J', 'L', '.'}
// possibleDown['L'] = []byte{'-', '7', 'F', '#', '.'}

// possibleLeft := make(map[byte][]byte)
// possibleLeft['|'] = []byte{'|', 'J', '7', '#', '.'}
// possibleLeft['-'] = []byte{'-', 'F', 'L', '.'}
// possibleLeft['F'] = []byte{'|', 'J', '7', '#', '.'}
// possibleLeft['J'] = []byte{'-', 'F', 'L', '.'}
// possibleLeft['7'] = []byte{'-', 'F', 'L', '.'}
// possibleLeft['L'] = []byte{'|', 'J', '7', '#', '.'}

// possibleRight := make(map[byte][]byte)
// possibleRight['|'] = []byte{'L', 'F', '|', '#', '.'}
// possibleRight['-'] = []byte{'J', '7', '-', '.'}
// possibleRight['F'] = []byte{'J', '7', '-', '.'}
// possibleRight['J'] = []byte{'L', 'F', '|', '#', '.'}
// possibleRight['7'] = []byte{'L', 'F', '|', '#', '.'}
// possibleRight['L'] = []byte{'J', '7', '-', '.'}

var (
	possibleUp = map[byte][]byte{

		'|': []byte{'|', 'F', '7', '.'},
		'-': []byte{'L', 'J', '-', '#', '.'},
		'F': []byte{'L', 'J', '-', '#', '.'},
		'J': []byte{'|', 'F', '7', '.'},
		'7': []byte{'L', 'J', '-', '#', '.'},
		'L': []byte{'|', 'F', '7', '.'},
	}

	possibleDown = map[byte][]byte{

		'|': []byte{'|', 'J', 'L', '.'},
		'-': []byte{'-', '7', 'F', '#', '.'},
		'F': []byte{'|', 'J', 'L', '.'},
		'J': []byte{'-', '7', 'F', '#', '.'},
		'7': []byte{'|', 'J', 'L', '.'},
		'L': []byte{'-', '7', 'F', '#', '.'},
	}

	possibleLeft = map[byte][]byte{

		'|': []byte{'|', 'J', '7', '#', '.'},
		'-': []byte{'-', 'F', 'L', '.'},
		'F': []byte{'|', 'J', '7', '#', '.'},
		'J': []byte{'-', 'F', 'L', '.'},
		'7': []byte{'-', 'F', 'L', '.'},
		'L': []byte{'|', 'J', '7', '#', '.'},
	}

	possibleRight = map[byte][]byte{

		'|': []byte{'L', 'F', '|', '#', '.'},
		'-': []byte{'J', '7', '-', '.'},
		'F': []byte{'J', '7', '-', '.'},
		'J': []byte{'L', 'F', '|', '#', '.'},
		'7': []byte{'L', 'F', '|', '#', '.'},
		'L': []byte{'J', '7', '-', '.'},
	}
)

func getAllPossible() (map[byte][]byte, map[byte][]byte, map[byte][]byte, map[byte][]byte) {

	return possibleUp, possibleRight, possibleDown, possibleLeft
}

// for {
// 	origcnt := cnt
// 	for i := range len(board) - 2 {
// 		for j := range len(board[0]) - 2 {
// 			ii := i + 1
// 			jj := j + 1

// 			if board[ii][jj] == '.' {
// 				ps := potentialTiles(board, [2]int{ii, jj})
// 				if len(ps) == 2 {
// 					// board[ii][jj] = ps[0]
// 					bpy := [][]byte{}
// 					for _, b := range board {
// 						bpy = append(bpy, slices.Clone(b))
// 					}
// 					if ok, remaining := canExploreOnce(bpy, ps[0], [2]int{ii, jj}, cnt, nextCache, individualCache); ok {
// 						fmt.Println("aha,", ii, jj, remaining)
// 						board[ii][jj] = ps[1]
// 						cnt--
// 					} else if ok, remaining := canExploreOnce(bpy, ps[1], [2]int{ii, jj}, cnt, nextCache, individualCache); ok {
// 						fmt.Println("aha2,", ii, jj, remaining)
// 						board[ii][jj] = ps[0]
// 						cnt--
// 					}
// 				}
// 			}
// 		}
// 	}
// 	newOptions := -1
// 	it := 0
// 	for newOptions != 0 {
// 		it += 1
// 		newOptions = 0
// 		for i := range len(board) - 2 {
// 			for j := range len(board[0]) - 2 {
// 				ii := i + 1
// 				jj := j + 1

// 				p := potentialTiles(board, [2]int{ii, jj})
// 				if len(p) == 1 {
// 					board[ii][jj] = p[0]
// 					cnt--
// 					newOptions += 1
// 				}
// 			}
// 		}
// 	}
// 	if cnt == origcnt {
// 		break
// 	}
// }
