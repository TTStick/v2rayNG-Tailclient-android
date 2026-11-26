package main

import (
	"fmt"
	"log"
	"net/http"
	"os"
	"time"

	"tailscale.com/tsnet"
)

func main() {
	key := os.Getenv("TS_AUTHKEY")
	control := os.Getenv("TS_CONTROL")
	dir := os.Getenv("TS_DIR")
	if dir == "" {
		dir = "/tmp/tsnet-testpeer"
	}
	if control == "" {
		control = "http://127.0.0.1:8080"
	}
	srv := &tsnet.Server{
		Hostname:   "testpeer",
		Dir:        dir,
		AuthKey:    key,
		ControlURL: control,
		Logf:       log.Printf,
		UserLogf:   log.Printf,
	}
	defer srv.Close()

	ln, err := srv.Listen("tcp", ":8081")
	if err != nil {
		log.Fatalf("listen: %v", err)
	}
	ip4, ip6 := srv.TailscaleIPs()
	log.Printf("testpeer serving on http://%s:8081 / http://%s:8081", ip4, ip6)
	mux := http.NewServeMux()
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		fmt.Fprintf(w, "hello from testpeer\nhost=%s\npath=%s\ntime=%s\n", r.Host, r.URL.Path, time.Now().Format(time.RFC3339))
	})
	mux.HandleFunc("/lookup", func(w http.ResponseWriter, r *http.Request) {
		name := r.URL.Query().Get("name")
		ips, err := srv.LookupIP(r.Context(), "ip", name)
		fmt.Fprintf(w, "name=%s ips=%v err=%v\n", name, ips, err)
	})
	mux.HandleFunc("/qdns", func(w http.ResponseWriter, r *http.Request) {
		name := r.URL.Query().Get("name")
		qtype := r.URL.Query().Get("type")
		if qtype == "" {
			qtype = "A"
		}
		lc, err := srv.LocalClient()
		if err != nil {
			fmt.Fprintf(w, "client err=%v\n", err)
			return
		}
		bs, resolvers, err := lc.QueryDNS(r.Context(), name, qtype)
		fmt.Fprintf(w, "name=%s type=%s len=%d resolvers=%v err=%v bytes=%x\n", name, qtype, len(bs), resolvers, err, bs)
	})
	mux.HandleFunc("/status", func(w http.ResponseWriter, r *http.Request) {
		lc, err := srv.LocalClient()
		if err != nil {
			fmt.Fprintf(w, "err=%v\n", err)
			return
		}
		st, err := lc.Status(r.Context())
		if err != nil {
			fmt.Fprintf(w, "err=%v\n", err)
			return
		}
		fmt.Fprintf(w, "state=%s dns=%+v suffix=%s\n", st.BackendState, st.CurrentTailnet, st.MagicDNSSuffix)
	})
	go func() {
		log.Printf("admin http on 127.0.0.1:18081")
		_ = http.ListenAndServe("127.0.0.1:18081", mux)
	}()
	log.Fatal(http.Serve(ln, mux))
}
