-- Zhy Rime 0.1.0 Beta 2. One-edit lookups against the offline frequency order.
local M={}
local rank={}
local path=rime_api.get_user_data_dir().."/lua/zhyrime_words.txt"
local f=io.open(path,"rb")
if f then
  local n=0
  for word in f:lines() do n=n+1; rank[word]=n end
  f:close()
else
  log.error("Zhy Rime: missing English spelling index")
end

-- Some frequent misspellings also occur as tokens in the frequency list.
local usual={teh="the",recieve="receive",recieved="received",seperate="separate",
  definately="definitely",occured="occurred",accomodate="accommodate",
  acommodate="accommodate",untill="until",wierd="weird",adress="address",
  becuase="because",langauge="language",reserach="research"}
function M.known(s) return rank[s]~=nil and not usual[s] end
local alphabet="abcdefghijklmnopqrstuvwxyz"
local function nearest(w)
  local seen,out={},{}
  local function offer(v)
    if not seen[v] and rank[v] and not usual[v] then
      seen[v]=true
      out[#out+1]=v
    end
  end
  for i=1,#w+1 do
    local before,after=w:sub(1,i-1),w:sub(i+1)
    if i<=#w then offer(before..after) end
    if i<#w then offer(before..w:sub(i+1,i+1)..w:sub(i,i)..w:sub(i+2)) end
    local tail=w:sub(i)
    for j=1,26 do
      local start=before..alphabet:sub(j,j)
      offer(start..tail)
      if i<=#w then offer(start..after) end
    end
  end
  table.sort(out,function(a,b) return rank[a]<rank[b] end)
  return out
end
local cache,order={},{}
function M.suggest(w,has_prefix)
  if usual[w] then return {usual[w]} end
  if has_prefix or rank[w] or #w<4 or #w>24 or w:find("[^a-z]") then return {} end
  if not cache[w] then
    if #order>=256 then cache[table.remove(order,1)]=nil end
    order[#order+1]=w
    cache[w]=nearest(w)
  end
  return cache[w]
end
return M
