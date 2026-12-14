import tempfile,subprocess
from pathlib import Path
from easyvideoconverter.converter import ConversionWorker
from easyvideoconverter.backend import Backend
from easyvideoconverter.main_window import MainWindow
b=Backend()
b.encoders['libx264']=True
with tempfile.TemporaryDirectory() as folder:
 p=Path(folder)/'a.mp4'
 subprocess.run([b.ffmpeg,'-loglevel','error','-f','lavfi','-i','color=blue:s=320x240:d=1','-c:v','libx264',str(p)],check=True)
 info=b.probe(str(p))
 info['size']=2**34
 job=dict(id=1,path=str(p),info=info)
 w=ConversionWorker(b,[job],dict(output_dir=folder,codec='h264',quality='balanced',use_gpu=False))
 results=[]
 w.queue_finished.connect(lambda *a:results.append(a))
 w.job_failed.connect(lambda i,e:print(e))
 w.run()
 print(results)
 assert results[-1][2]>2**32 and (p.parent/'a (1).mp4').exists()
 w.settings['output_dir']=str(p)
 w.run()
 assert results[-1][1]==1
 w.settings['output_dir']=folder
 def interrupt(args,out,*rest):
  Path(out).write_bytes(b'partial')
  w.cancel()
  return 1
 w._run_ffmpeg=interrupt
 w.run()
 assert results[-1][-1] and len(list(p.parent.iterdir()))==2
 print('Converter PASS')
