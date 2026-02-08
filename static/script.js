function formatSummary(text){
  const lines=text.split("\n").map(l=>l.trim()).filter(Boolean)
  let html=""
  let inList=false

  for(const line of lines){
    if(
      line.startsWith("-") ||
      line.startsWith("•") ||
      line.match(/^\d+\./)
    ){
      if(!inList){
        html+="<ul>"
        inList=true
      }
      html+=`<li>${line.replace(/^[-•\d.]+\s*/,"")}</li>`
    }else{
      if(inList){
        html+="</ul>"
        inList=false
      }
      html+=`<p>${line}</p>`
    }
  }

  if(inList){
    html+="</ul>"
  }

  return html
}

async function summarize(){
  const url=document.getElementById("url").value
  const output=document.getElementById("output")
  const status=document.getElementById("status")

  if(!url){
    status.textContent="Please enter a URL"
    return
  }

  status.textContent="Summarizing…"
  output.innerHTML=""

  try{
    const res=await fetch("/summarize",{
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({url})
    })

    const data=await res.json()

    if(data.error){
      status.textContent="Error"
      output.innerHTML=`<p class="error">${data.error}</p>`
    }else{
      status.textContent="Summary"
      output.innerHTML=formatSummary(data.summary)
    }
  }catch(err){
    status.textContent="Request failed"
    output.innerHTML=`<p class="error">${err}</p>`
  }
}
