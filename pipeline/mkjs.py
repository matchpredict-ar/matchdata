import base64,sys
i=sys.argv[1]
h=open('a8/%s.html'%i,'rb').read()
b=base64.b64encode(h).decode()
js=("const b64='%s';"
    "const html=new TextDecoder().decode(Uint8Array.from(atob(b64),c=>c.charCodeAt(0)));"
    "const cm=document.querySelector('.CodeMirror');"
    "if(!cm||!cm.CodeMirror) return {err:'no cm'};"
    "cm.CodeMirror.setValue(html);"
    "cm.CodeMirror.save&&0;"
    "return {len:cm.CodeMirror.getValue().length,filesize:%d};" % (b,len(h)))
open('/tmp/js_cm.js','w').write(js)
print('js for',i,'html',len(h))
