package main

import (
	"bufio"
	"fmt"
	"os"
	"slices"
	"strings"
)

func main() {
	f, err := os.Open("input.txt")
	if err != nil {
		panic(err)
	}

	s := bufio.NewScanner(f)
	parents := make(map[string][]string)
	children := make(map[string][]string)
	for s.Scan() {
		line := s.Text()
		parts := strings.Split(line, " ")
		parent := parts[1]
		if _, ok := parents[parent]; !ok {
			parents[parent] = []string{}
		}
		if _, ok := children[parent]; !ok {
			children[parent] = []string{}
		}
		child := parts[7]

		parents[child] = append(parents[child], parent)
		children[parent] = append(children[parent], child)

	}
	if s.Err() != nil {
		panic(err)
	}

	fmt.Println(parents)
	fmt.Println(children)

	processing := []string{}
	for k, v := range parents {
		if len(v) == 0 {
			processing = append(processing, k)
		}
	}

	type workerState struct {
		task  string
		start int
	}
	const NO_WORKERS = 5
	workers := [NO_WORKERS]workerState{} // {} means no work

	removed := make(map[string]struct{})
	order := []string{}
	epoch := -1

	for {
		epoch += 1
		fmt.Println(epoch, processing, workers)

		if len(processing) == 0 && workers == [NO_WORKERS]workerState{} {
			fmt.Println(epoch)
			break
		}

		// first find whatever is available for processing
		slices.Sort(processing)

		fmt.Println(processing)

		// take the first NO_WORKERS tasks
		nextToProcess := []string{}
		for i := range NO_WORKERS {
			if i == len(processing) {
				break
			}
			nextToProcess = append(nextToProcess, string(processing[i]))
		}
		fmt.Println("next to process", nextToProcess)

		// figure out how many tasks I can dispatch

		if len(nextToProcess) != 0 {
			tasksDispatched := 0
			for i := range NO_WORKERS {
				task := nextToProcess[tasksDispatched]
				if workers[i] == (workerState{}) {
					workers[i] = workerState{
						task:  task,
						start: epoch,
					}
					fmt.Println("wtf worker", workers, task)
					tasksDispatched += 1
					// dispatched everything, or no more workers available
					if tasksDispatched == len(nextToProcess) {
						break
					}
				}
			}
			processing = processing[tasksDispatched:]
		}

		// only remove from dispatch

		// now the worker side

		for i := range NO_WORKERS {
			// this worker is doing work
			if workers[i] != (workerState{}) {
				task := workers[i].task
				start := workers[i].start

				taskLen := 60 + int(task[0]) - int('A') + 1
				if epoch-start == taskLen-1 {
					if _, ok := removed[task]; ok {
						// panic("should never happen")
					}
					removed[task] = struct{}{}
					order = append(order, task)

					// add any children, if all parents removed
					next := children[task]
					for _, c := range next {
						prev := parents[c]
						shouldProcessNext := true
						for _, p := range prev {
							if _, ok := removed[p]; !ok {
								shouldProcessNext = false
								break
							}
						}
						if shouldProcessNext {
							processing = append(processing, c)
						}
					}
					workers[i] = (workerState{})
				}
			}
		}
	}

	fmt.Println(strings.Join(order, ""))
}

func part1() {
	f, err := os.Open("input.txt")
	if err != nil {
		panic(err)
	}

	s := bufio.NewScanner(f)
	parents := make(map[string][]string)
	children := make(map[string][]string)
	for s.Scan() {
		line := s.Text()
		parts := strings.Split(line, " ")
		parent := parts[1]
		if _, ok := parents[parent]; !ok {
			parents[parent] = []string{}
		}
		if _, ok := children[parent]; !ok {
			children[parent] = []string{}
		}
		child := parts[7]

		parents[child] = append(parents[child], parent)
		children[parent] = append(children[parent], child)

	}
	if s.Err() != nil {
		panic(err)
	}

	fmt.Println(parents)
	fmt.Println(children)

	processing := []string{}
	for k, v := range parents {
		if len(v) == 0 {
			processing = append(processing, k)
		}
	}

	fmt.Println(processing)

	removed := make(map[string]struct{})
	order := []string{}
	for len(processing) != 0 {
		slices.Sort(processing)
		curr := processing[0]
		processing = processing[1:]

		removed[curr] = struct{}{}
		order = append(order, curr)

		next := children[curr]
		for _, c := range next {
			prev := parents[c]
			shouldProcessNext := true
			for _, p := range prev {
				if _, ok := removed[p]; !ok {
					shouldProcessNext = false
					break
				}
			}
			if shouldProcessNext {
				processing = append(processing, c)
			}
		}
	}

	fmt.Println(strings.Join(order, ""))
}
