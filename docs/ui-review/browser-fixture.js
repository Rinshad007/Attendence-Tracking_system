(() => {
  const day = new Date(); const today = day.getFullYear() + '-' + String(day.getMonth()+1).padStart(2,'0') + '-' + String(day.getDate()).padStart(2,'0');
  window.reviewMode = 'empty';
  window.reviewRecords = [];
  const people = [{id:901,name:'Demo Learner With A Very Long Employee Name',image_path:null}];
  window.XMLHttpRequest = class {
    constructor(){this.onloadend=null; this.upload=new EventTarget();}
    open(method,url){this.method=method;this.url=url;}
    setRequestHeader(){}
    getAllResponseHeaders(){return 'content-type: application/json';}
    abort(){this.onabort?.();}
    send(body){
      const mode=window.reviewMode;
      const finish=()=>{
        this.status=200; let data;
        if(mode==='error'){this.status=503;data={detail:'Test service unavailable'};}
        else if(this.url.includes('/attendance/scan')){
          if(mode==='duplicate'){this.status=409;data={detail:'Demo Learner: Attendance already marked today'};}
          else if(mode==='unknown'){this.status=400;data={detail:'Face not recognized. Use a registered face and good lighting.'};}
          else {const record={id:901,employee_id:901,attendance_date:today,check_in:'09:05:00',check_out:null,status:'Present'};window.reviewRecords=[record];data={employee_name:people[0].name,message:'Check-in successful',attendance:record};}
          window.reviewPayload=JSON.parse(body);
        } else if(this.url.includes('/employees/')) data=people;
        else data=mode==='partial' ? [{id:902,employee_id:999,attendance_date:today,check_in:'09:10:00',check_out:null,status:'Present'}] : window.reviewRecords;
        this.responseText=JSON.stringify(data);this.readyState=4;this.onloadend?.();
      };
      setTimeout(finish,mode==='loading'?1500:50);
    }
  };
  Object.defineProperty(navigator.mediaDevices,'getUserMedia',{configurable:true,value:async()=>{
    if(window.reviewMode==='permission')throw new DOMException('Test permission denied','NotAllowedError');
    const canvas=document.createElement('canvas');canvas.width=640;canvas.height=480;
    const context=canvas.getContext('2d');context.fillStyle='#e3eae5';context.fillRect(0,0,640,480);context.fillStyle='#50735f';context.font='24px sans-serif';context.fillText('Synthetic test camera',170,240);
    window.reviewStream=canvas.captureStream(1);return window.reviewStream;
  }});
})();
