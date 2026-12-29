-- One private database per Rime user directory. No raw keystrokes or sentences.
local spell=require("zhyrime_spell")
local M={}
local db
local groups,counts,pending,queue={},{},{},{}
local function eligible(w)
  if #w<3 or #w>32 then return false end
  return w:match("^[A-Za-z]+$")~=nil or w:match("^%a%a+%-?%d%d?%d?%d?$")~=nil
end
local function index(word,n)
  local k=word:sub(1,2):lower()
  local g=groups[k] or {}
  groups[k]=g
  g[word]=n
  counts[word]=n
end
local function load()
  local handle=LevelDb("zhyrime_learn_v1")
  if not handle:open() then error("open") end
  db=handle
  for key,v in db:query("w/"):iter() do
    local w=key:sub(3)
    if eligible(w) and tonumber(v) then index(w,tonumber(v)) end
  end
end
local initialized=false
function M.start()
  if not initialized then
    initialized=true
    if not pcall(load) then log.error("Zhy Rime: learning database unavailable") end
  end
end
local function score(word)
  return counts[word] or 0
end
local function remember(w)
  local n=math.min(1000000,score(w)+1)
  index(w,n)
  if db then db:update("w/"..w,tostring(n)) end
end
function M.confirm(raw,text)
  if not eligible(text) then return end
  local key=text:lower()
  if score(text)>0 or spell.known(key) then
    remember(text)
    return
  end
  -- Only explicitly confirmed words. Unconfirmed strings stay in a bounded RAM cache.
  if raw~=text then return end
  if not pending[text] then
    if #queue>=256 then pending[table.remove(queue,1)]=nil end
    queue[#queue+1]=text
    pending[text]=0
  end
  pending[text]=pending[text]+1
  if pending[text]>=3 then
    if #spell.suggest(key,false)==0 then remember(text) end
    pending[text]=nil
  end
end
function M.matches(input)
  local out={}
  if #input<2 then return out end
  local prefix=input:lower()
  local upper=input:match("^%u%u+$")
  local title=input:match("^%u%l+$")
  local found={}
  for w,n in pairs(groups[prefix:sub(1,2)] or {}) do
    if w:lower():sub(1,#prefix)==prefix and #w>#input then
      local text=w
      if spell.known(w:lower()) then
        if upper then text=w:upper()
        elseif title then text=w:sub(1,1):upper()..w:sub(2):lower()
        elseif input==prefix then text=w:lower() end
      end
      found[text]=(found[text] or 0)+n
    end
  end
  for w in pairs(found) do out[#out+1]=w end
  table.sort(out,function(a,b)
    if found[a]==found[b] then return a<b end
    return found[a]>found[b]
  end)
  return out
end
return M
