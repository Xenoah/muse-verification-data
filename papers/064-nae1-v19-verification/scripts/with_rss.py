import runpy,sys,resource,time
t=time.time(); runpy.run_path(sys.argv[1],run_name='__main__')
print(f"WALL {time.time()-t:.1f}s PEAK_RSS_KB {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}")
