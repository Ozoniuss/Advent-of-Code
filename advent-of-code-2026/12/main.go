package main

import (
	"bufio"
	"container/heap"
	"fmt"
	"maps"
	"math"
	"os"
	"slices"
	"strings"
)

var (
	LEFT  = [2]int{0, 1}
	RIGHT = [2]int{0, -1}
	UP    = [2]int{-1, 0}
	DOWN  = [2]int{1, 0}
)

func printBoard2(b [][]byte, step int) {
	for i, line := range b {
		o := strings.Builder{}
		for k := range line {
			o.WriteByte(line[k])
			if k%step == step-1 {
				o.WriteString("  ")
			}
		}
		fmt.Println(o.String())
		if i%step == step-1 {
			fmt.Println()
		}
	}

}

func printBoard(b [][]byte) {
	for _, line := range b {
		fmt.Println(string(line))
	}
}

func stringBoard(b [][]byte) string {
	str := strings.Builder{}
	for _, line := range b {
		str.WriteString(string(line))
		str.WriteByte('\n')
	}
	return str.String()
}

func clone(b [][]byte) [][]byte {
	n := make([][]byte, 0, len(b))
	for i := range len(b) {
		n = append(n, slices.Clone(b[i]))
	}
	return n
}

type roomcacheval struct {
	srcdir  [2]int
	destdir [2]int
	len     int
	board   string
}

func main() {

	f, err := os.Open("input.txt")
	if err != nil {
		panic(err)
	}

	rooms := make(map[byte][2][][]byte)

	s := bufio.NewScanner(f)
	var currentRoom byte = 0
	currentRoomIdx := 0
	var currentboard [][]byte
	for s.Scan() {
		line := s.Text()

		line = strings.TrimSpace(line)

		// new board
		if line == "" {
			if len(currentboard) != 0 {
				v := rooms[currentRoom]
				v[currentRoomIdx%2] = currentboard
				rooms[currentRoom] = v

				currentRoomIdx += 1

				currentboard = [][]byte{}
			}
			continue
		}

		if line[:4] == "Room" {
			currentRoom = line[6]
			currentRoomIdx = 0
			currentboard = make([][]byte, 0)
			continue
		}

		currentboard = append(currentboard, []byte(line))
	}
	v := rooms[currentRoom]
	v[currentRoomIdx%2] = currentboard
	rooms[currentRoom] = v
	if s.Err() != nil {
		panic(s.Err())
	}

	R, C := len(rooms['T'][0]), len(rooms['T'][1])

	roomcache := make(map[byte][]roomcacheval)

	for room := range rooms {
		srcdirs := [][2]int{UP, RIGHT, LEFT, DOWN}
		for _, s := range srcdirs {
			destdirs := [][2]int{UP, RIGHT, LEFT, DOWN}
			for _, d := range destdirs {
				ln, hf, exploredb := explore(clone(rooms[room][1]), s, d)
				if hf {
					roomcache[room] = append(roomcache[room], roomcacheval{
						srcdir:  s,
						destdir: d,
						len:     ln,
						board:   stringBoard(exploredb),
					})
				}
			}
		}
	}

	for r, val := range roomcache {
		for _, vv := range val {
			fmt.Printf("%c %v %v %d\n", r, vv.srcdir, vv.destdir, vv.len)
			fmt.Println(vv.board)
		}
	}

	testc := clone(rooms['T'][0])
	fmt.Println(DijkstraHeap(testc, node{pos: [2]int{2, 0}, dir: RIGHT}, roomcache))

	curr := clone(rooms['T'][0])
	for range 0 {
		m := expandMundanely(curr, rooms, R, C)
		curr = expandRecursively(curr, rooms, R, C)
		// printBoard(curr)
		fmt.Println(getPatterns(m, R, C))

		explore(m, [2]int{}, [2]int{})

		fmt.Println((getPatterns(m, R, C)))

		// slices.Reverse(letterseq)
		// fmt.Println(string(letterseq))
		// printBoard(m)
	}

}

func getPatterns(src [][]byte, R, C int) map[string]int {
	ret := map[string]int{}

	for i := 0; i < len(src); i += R {
		for j := 0; j < len(src[0]); j += C {
			pb := strings.Builder{}
			for ii := i; ii < i+R; ii++ {
				for jj := j; jj < j+C; jj++ {
					pb.WriteByte(src[ii][jj])
				}
				pb.WriteByte('\n')
			}
			pattern := pb.String()
			// if strings.Contains(pattern, "@") {
			ret[pattern] += 1
			// }
		}
	}
	return ret
}

func expandRecursively(src [][]byte, rooms map[byte][2][][]byte, R, C int) [][]byte {

	SIZE := len(src) * R

	dest := make([][]byte, SIZE)
	for i := range SIZE {
		dest[i] = make([]byte, SIZE)
	}

	for i := range len(src) {
		for j := range len(src[0]) {
			room := src[i][j]
			for x := range R {
				for y := range C {
					// fmt.Println("i,j,x,y", i, j, x, y, R*i+x, C*j+y)
					dest[R*i+x][C*j+y] = rooms[room][0][x][y]
				}
			}
		}
	}

	return dest
}

func expandMundanely(src [][]byte, rooms map[byte][2][][]byte, R, C int) [][]byte {

	SIZE := len(src) * R

	dest := make([][]byte, SIZE)
	for i := range SIZE {
		dest[i] = make([]byte, SIZE)
	}

	for i := range len(src) {
		for j := range len(src[0]) {
			room := src[i][j]
			// fmt.Printf("room %c\n", room)
			for x := range R {
				for y := range C {
					dest[R*i+x][C*j+y] = rooms[room][1][x][y]
				}
			}
		}
	}

	return dest
}

func explore(board [][]byte, srcdir, destdir [2]int) (int, bool, [][]byte) {

	R, C := len(board), len(board[0])

	if srcdir == LEFT && destdir == RIGHT {
		return 0, false, nil
	}
	if srcdir == UP && destdir == DOWN {
		return 0, false, nil
	}
	if srcdir == RIGHT && destdir == LEFT {
		return 0, false, nil
	}
	if srcdir == DOWN && destdir == UP {
		return 0, false, nil
	}

	startx, starty, destx, desty := -1, -1, -1, -1

	if srcdir == [2]int{0, 1} {
		starty = 0
	} else if srcdir == [2]int{0, -1} {
		starty = C - 1
	} else if srcdir == [2]int{-1, 0} {
		startx = R - 1
	} else if srcdir == [2]int{1, 0} {
		startx = 0
	}

	if destdir == [2]int{0, 1} {
		desty = C - 1
	} else if destdir == [2]int{0, -1} {
		desty = 0
	} else if destdir == [2]int{-1, 0} {
		destx = 0
	} else if destdir == [2]int{1, 0} {
		destx = R - 1
	}

	type qstate struct {
		pos [2]int
		len int
	}

	sd := math.MaxInt
	var finalv map[[2]int][2]int
	var finald [2]int = [2]int{-1, -1}
	hasFound := false

	for i := range R {
		for j := range C {
			s := [2]int{i, j}

			if s[0] != startx && s[1] != starty {
				continue
			}
			if board[i][j] == '#' {
				continue
			}

			visited := map[[2]int][2]int{}
			visited[s] = [2]int{-1, -1}
			q := []qstate{{
				pos: s,
				len: 0,
			}}
			for len(q) != 0 {
				// fmt.Println("step", q[0].len)
				x, y := q[0].pos[0], q[0].pos[1]
				currl := q[0].len
				q = q[1:]

				// reached a dest
				if x == destx || y == desty {
					if currl <= sd {
						// fmt.Println("start, end", s, [2]int{x, y})
						// fmt.Println("q", len(q))
						sd = min(sd, currl)
						finalv = maps.Clone(visited)
						finald = [2]int{x, y}
						hasFound = true
						break
					}

				}
				nextd := [][2]int{
					{0, 1},
					{0, -1},
					{1, 0},
					{-1, 0},
				}

				for _, d := range nextd {
					next := [2]int{x + d[0], y + d[1]}
					if next[0] < 0 || next[0] >= len(board) || next[1] < 0 || next[1] >= len(board[0]) {
						continue
					}
					if board[next[0]][next[1]] == '#' {
						continue
					}
					if _, ok := visited[next]; ok {
						continue
					}
					visited[next] = [2]int{x, y}
					q = append(q, qstate{
						pos: next,
						len: currl + 1,
					})
				}
			}

		}
	}

	m := clone(board)
	dest := finald
	for dest != [2]int{-1, -1} {
		// letterseq = append(letterseq, curr[dest[0]][dest[1]])
		m[dest[0]][dest[1]] = '@'
		dest = finalv[dest]
		hasFound = true
	}
	// source == dest

	return sd, hasFound, m
}

func countPatterns(board [][]byte, SECTION int, div int) ([]int, [][]int) {
	retv := make([]int, SECTION)
	rets := make([][]int, 0, SECTION)
	for range SECTION {
		rets = append(rets, make([]int, SECTION))
	}

	for i := range len(board) {
		for j := range len(board[0]) {
			// fmt.Println(i, j, div, i/div, j/div, string(board[i][j]))
			if board[i][j] == '@' {
				retv[j/div] += 1
				rets[i/div][j/div] += 1
			}
		}
	}

	t := 0
	for _, x := range retv {
		t += x
	}

	return retv, rets

}

// heapItem is an entry in the priority queue.
type heapItem struct {
	node int
	dist int
}

type minHeap []heapItem

func (h minHeap) Len() int           { return len(h) }
func (h minHeap) Less(i, j int) bool { return h[i].dist < h[j].dist }
func (h minHeap) Swap(i, j int)      { h[i], h[j] = h[j], h[i] }

func (h *minHeap) Push(x any) {
	*h = append(*h, x.(heapItem))
}

func (h *minHeap) Pop() any {
	old := *h
	n := len(old)
	item := old[n-1]
	*h = old[:n-1]
	return item
}

func diridx(d [2]int) int {
	arr := [][2]int{LEFT, UP, RIGHT, DOWN}
	for i := range [][2]int{LEFT, UP, RIGHT, DOWN} {
		if d == arr[i] {
			return i
		}
	}
	panic("lol")
}

type node struct {
	pos [2]int
	dir [2]int
}

func nodeIdx(n node, R int) int {
	return 4*R*n.pos[0] + 4*n.pos[1] + diridx(n.dir)
}

// DijkstraHeap returns shortest distances and the predecessor map from start.
// Time complexity: O((E + V) log V).
func DijkstraHeap(board [][]byte, src node, roomcache map[byte][]roomcacheval) (dist []int, prev []int) {

	R, C := len(board), len(board[0])

	type edge struct {
		to  int
		len int
	}

	edges := make([][]edge, 4*R*C)
	for i := range R {
		for j := range C {
			for _, dir := range [][2]int{LEFT, UP, RIGHT, DOWN} {
				vals, ok := roomcache[board[i][j]]
				if ok {
					n := node{
						pos: [2]int{i, j},
						dir: dir,
					}
					for _, v := range vals {
						if v.srcdir == dir {
							nextpos := [2]int{i + v.destdir[0], j + v.destdir[1]}
							x, y := nextpos[0], nextpos[1]
							if x >= 0 && x < R && y >= 0 && y < C {
								edges[nodeIdx(n, R)] = append(edges[nodeIdx(n, R)], edge{
									to: nodeIdx(node{
										pos: nextpos,
										dir: v.destdir,
									}, R),
									len: v.len,
								})
							}
						}
					}
				}
			}
		}
	}

	dist = make([]int, 4*R*C)
	prev = make([]int, 4*R*C)

	for i := range dist {
		dist[i] = math.MaxInt
		prev[i] = -1
	}

	srcnode := 4*R*src.pos[0] + 4*src.pos[1] + diridx(src.dir)
	dist[srcnode] = 0
	fmt.Println(srcnode)

	pq := &minHeap{{node: srcnode, dist: 0}}
	heap.Init(pq)

	for pq.Len() > 0 {
		item := heap.Pop(pq).(heapItem)
		u := item.node

		// Skip stale entries (a shorter path was already found).
		if item.dist > dist[u] {
			fmt.Println("sip")
			continue
		}

		fmt.Println("llol", edges[u])
		for _, e := range edges[u] {
			fmt.Println("edge", e, u)
			if alt := dist[u] + e.len; alt < dist[e.to] {
				dist[e.to] = alt
				prev[e.to] = u
				heap.Push(pq, heapItem{node: e.to, dist: alt})
			}
		}
	}

	return dist, prev
}

// ReconstructPath returns the node sequence on the shortest path from start to end.
// Returns nil if end is unreachable from start.
func ReconstructPath(prev []int, start, end int) []int {
	if prev[end] == -1 && end != start {
		return nil // end is unreachable
	}

	var path []int
	for at := end; at != -1; at = prev[at] {
		path = append(path, at)
	}

	// Reverse in place.
	for i, j := 0, len(path)-1; i < j; i, j = i+1, j-1 {
		path[i], path[j] = path[j], path[i]
	}
	return path
}
