-- English completion and decimal punctuation for the two Luna schemas.
local M = {}
local spell=require("zhyrime_spell")
local learning=require("zhyrime_learning")
local accept, pass, skip = 1, 0, 2
local function is_word(s, en)
  return s:match("^[a-zA-Z][a-zA-Z0-9%-]*$") and (en or s:match("^[A-Z]"))
end
local function finish(engine, text)
  engine.context:clear()
  engine:commit_text(text)
  return accept
end
local function choice(c, number, page)
  local seg = c.composition:back()
  if not seg then return end
  local i = seg.selected_index
  if number then
    if number>page then return end
    i = math.floor(i/page)*page + number-1
  end
  local cand = seg:get_candidate_at(i)
  if cand then return cand.text end
end
M.processor = {}
function M.processor.init(env)
  env.learn=env.engine.schema.config:get_bool("english/learning")~=false
  if env.learn then learning.start() end
  env.page = env.engine.schema.config:get_int("menu/page_size") or 9
  -- Native candidate clicks commit through the context. Keyboard selection below
  -- uses engine:commit_text directly and cannot fire this notifier a second time.
  env.hook=env.engine.context.commit_notifier:connect(function(c)
    local seg=c.composition:back()
    if env.learn and seg and seg:has_tag("zhyrime_input") and c.input~="." then
      learning.confirm(c.input,c:get_commit_text())
    end
  end)
end
function M.processor.fini(env)
  if env.hook then env.hook:disconnect() end
end
function M.processor.func(k, env)
  local e, code = env.engine, k.keycode
  local c = e.context
  local en = c:get_option("zhyrime_english")
  local shortcut = k:ctrl() or k:alt() or k:super()
  if code==0xffe1 or code==0xffe2 then
    if k:release() then
      local tap = env.tap==code and not shortcut
      env.tap = nil
      if tap and not en and c:is_composing() and not c:get_option("ascii_mode") then
        -- With unfinished pinyin, left Shift keeps the spelling for one word.
        -- Right Shift commits the Chinese candidate and starts English mode.
        if code==0xffe2 then
          c:commit()
          c:set_option("zhyrime_english",true)
        elseif c.input:match("^[a-z]+$") and not c:get_option("_zhyrime_inline") then
          local spelling=c.input
          c:clear()
          c:set_option("_zhyrime_inline",true)
          c:push_input(spelling)
        elseif c:get_option("_zhyrime_inline") or is_word(c.input,false) then
          finish(e,c.input)
        end
      elseif tap then
        if c:is_composing() then finish(e,c.input) end
        if c:get_option("ascii_mode") then
          c:set_option("ascii_mode",false)
          c:set_option("zhyrime_english",false)
        else
          c:set_option("zhyrime_english",not en)
        end
      end
    else
      env.tap = not shortcut and code or nil
    end
    return pass
  end
  if k:release() then return skip end
  env.tap=nil
  if shortcut or c:get_option("ascii_mode") then return skip end
  local raw=c.input
  local ch=code>=32 and code<=126 and string.char(code) or ""
  if code>=0xffb0 and code<=0xffb9 then ch=string.char(code-0xffb0+48) end
  local tab=code==0xff09 and not k:shift()
  local enter=code==0xff0d or code==0xff8d
  if raw=="." and c:get_option("_zhyrime_dot") then
    if ch:match("%d") then return finish(e,"."..ch) end
    if tab or ch=="." then return finish(e,"。") end
    if ch==" " or enter then return finish(e,".") end
    if ch~="" then finish(e,".") raw="" end
  end
  if raw=="" then
    if c:get_option("_zhyrime_dot") then c:set_option("_zhyrime_dot",false) end
    if c:get_option("_zhyrime_inline") then c:set_option("_zhyrime_inline",false) end
    if not en and ch=="." and not c:get_option("ascii_punct")
        and not c:get_option("full_shape")
        and (c.commit_history:latest_text() or ""):match("%d$") then
      c:set_option("_zhyrime_dot",true)
      c:push_input(".")
      return accept
    end
    if (en or ch:match("[A-Z]")) and ch:match("%a") then
      c:push_input(ch)
      return accept
    end
    if en and ch~="" then return pass end
    return skip
  end
  if not is_word(raw,en or c:get_option("_zhyrime_inline")) then return skip end
  local function confirm(text,suffix)
    if env.learn then learning.confirm(raw,text) end
    return finish(e,text..(suffix or ""))
  end
  -- Main row selects on the displayed page. Keypad digits remain literal.
  if code>=49 and code<=57 and not k:shift() then
    local text=choice(c,code-48,env.page)
    if text then return confirm(text) end
  end
  if ch:match("^[a-zA-Z0-9]$") then
    c:push_input(ch)
    return accept
  end
  if tab then
    local text=choice(c,2,env.page)
    if text then return confirm(text) end
    return accept
  end
  if enter then return confirm(raw) end
  if ch==" " then return confirm(choice(c,nil,env.page) or raw,en and " " or "") end
  if ch=="-" or ch=="=" then
    local seg=c.composition:back()
    if seg and (seg.selected_index>=env.page or (ch=="=" and seg:get_candidate_at(env.page))) then return skip end
    if ch=="-" then c:push_input(ch) return accept end
    return finish(e,raw..ch)
  end
  if ch:match("%p") then
    if en or ch:match("[._+']") then return finish(e,raw..ch) end
    finish(e,raw)
  end
  return skip
end
function M.segmentor(s,env)
  if s:get_current_start_position()~=0 then return true end
  local c, raw=env.engine.context,s.input
  if c:get_option("ascii_mode") then return true end
  if (raw=="." and c:get_option("_zhyrime_dot")) or is_word(raw,c:get_option("zhyrime_english") or c:get_option("_zhyrime_inline")) then
    local seg=Segment(0,#raw)
    seg.tags=Set{"zhyrime_input"}
    s:add_segment(seg)
    return false
  end
  return true
end
M.translator={}
local forms={windows={"Windows11","Windows10"},il={"IL6","IL-6"}}
function M.translator.init(env)
  env.learn=env.engine.schema.config:get_bool("english/learning")~=false
  env.correct=env.engine.schema.config:get_bool("english/correction")~=false
  env.words=Component.Translator(env.engine,"","table_translator@zhyrime_words")
  env.extra=Component.Translator(env.engine,"","table_translator@custom_phrase")
end
function M.translator.func(input,seg,env)
  if not seg:has_tag("zhyrime_input") then return end
  local seen={}
  local function emit(t,hint)
    if seen[t] then return end
    seen[t]=true
    yield(Candidate("zhyrime_input",seg.start,seg._end,t,hint or ""))
  end
  if input=="." then emit(".") emit("。") return end
  emit(input)
  local upper=input:match("^%u%u+$")
  local code=upper and input:lower() or input
  local fake=Segment(0,#code)
  fake.tags=Set{"abc"}
  local phrases=env.extra:query(input:lower(),fake)
  if phrases then
    for cand in phrases:iter() do
      if cand._end==#input and cand.text~=input then emit(cand.text) end
    end
  end
  local lower=input:lower()
  for _,t in ipairs(forms[lower] or {}) do emit(t) end
  local learned=env.learn and learning.matches(input) or {}
  for i=1,math.min(5,#learned) do emit(learned[i]) end
  if input:match("[%d%-]") then return end
  local words=env.words:query(code,fake)
  local normal={}
  if words then
    for cand in words:iter() do
      local t=upper and cand.text:upper() or cand.text
      if cand._end==#input and t~=input then normal[#normal+1]=t end
    end
  end
  local fixes=env.correct and spell.suggest(lower,#normal>0 or #learned>0) or {}
  for i=1,math.min(3,#fixes) do
    local t=fixes[i]
    if upper then t=t:upper()
    elseif input:match("^%u") then t=t:sub(1,1):upper()..t:sub(2) end
    emit(t,"纠错")
  end
  for _,t in ipairs(normal) do emit(t) end
  for i=6,#learned do emit(learned[i]) end
end
return M
