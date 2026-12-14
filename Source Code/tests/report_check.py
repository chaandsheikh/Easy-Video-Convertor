from PySide6.QtWidgets import QApplication,QFileDialog
from easyvideoconverter.main_window import MainWindow
from easyvideoconverter.backend import Backend
from unittest.mock import Mock,patch
from pathlib import Path
import tempfile,json
app=QApplication([])
b=Backend()
b.encoders={'libx264':True}
m=MainWindow(b)
m.files={i:dict(status='ready',path=str(i),info={'size':2**34},card=Mock()) for i in range(3)}
m.controller.start=Mock()
m.start_queue()
m.on_job_started(0,"libx264")
m.on_job_done(0,2**33,"result.mp4","")
m.on_job_failed(1,"Invalid")
m.on_job_started(2,"libx264")
m.on_queue_finished(1,1,2**33,True)
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'test.json'
 with patch.object(QFileDialog,'getSaveFileName',return_value=(str(p),'')):m.report_btn.click()
 data=json.loads(p.read_text())
 assert data['0']['output_bytes']==2**33 and data['1']['status']=='failed' and data['2']['status']=='cancelled'
m.retry_btn.click()
assert [j['id'] for j in m.controller.start.call_args.args[0]]==[1,2]
print('Batch reports and retry PASS')
