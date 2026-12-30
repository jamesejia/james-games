#!/usr/bin/env python3
"""Turn the hand-researched fact table into a library. Usage: python3 -I build_tadc.py facts.psv out.json"""
import json,sys
src,out=sys.argv[1:3]
S={'WP':('Wikipedia','https://en.wikipedia.org/wiki/The_Amazing_Digital_Circus'),
'TVDB':('TheTVDB','https://www.thetvdb.com/series/the-amazing-digital-circus/allseasons/official'),
'TVT':('TV Tropes','https://tvtropes.org/pmwiki/pmwiki.php/Characters/TheAmazingDigitalCircus'),
'MS':('The Mary Sue','https://themarysue.com/complete-the-amazing-digital-circus-cast-list/'),
'RG':('TheReviewGeek','https://www.thereviewgeek.com/theamazingdigitalcircus-s1endingexplained/'),
'SMG':('SMG4 Wiki (Fandom)','https://supermarioglitchy4.fandom.com/wiki/THE_AMAZING_DIGITAL_CIRCUS_-_EP_1:_PILOT'),
'SIMKL':('Simkl','https://simkl.com/tv/2275259/the-amazing-digital-circus/memos/'),
'EB':('El-Balad','https://www.el-balad.com/16892508'),
'CJ':('Celluloid Junkie','https://celluloidjunkie.com/?p=116196'),
'WON':("What's on Netflix",'https://whats-on-netflix.com/news/the-amazing-digital-circus-the-last-act-coming-to-netflix-in-june-2026'),
'DEN':('Denfaminico Gamer','https://news.denfaminicogamer.jp/news/261205i'),
'BS':('BetaSeries','https://www.betaseries.com/en/show/the-amazing-digital-circus'),
'VAM':('V&A Mused','https://www.vam.ac.uk/mused/films-shows/6-fun-facts-amazing-digital-circus/'),
'CB':('ComicBook.com','https://comicbook.com/tv-shows/list/the-amazing-digital-circus-every-main-characters-ending-ranked/'),
'FB':('Filmibeat','https://www.filmibeat.com/the-amazing-digital-circus-sideshow-season-1-ws-7450.html')}
S.update({
'TR3':('Episode 3 fan transcript (TADC Wiki)','https://tadc.fandom.com/wiki/The_Mystery_Of_Mildenhall_Manor/Transcript'),
'TR5':('Episode 5 fan transcript, excerpt (TADC Wiki)','https://tadc.fandom.com/wiki/Untitled/Transcript'),
'TR6':('Episode 6 dialogue excerpt (SMG4 Wiki transcript)','https://supermarioglitchy4.fandom.com/wiki/THE_AMAZING_DIGITAL_CIRCUS_-_Ep_6:_They_All_Get_Guns/Transcript'),
'TR7':('Episode 7 fan transcript, excerpt (TADC Wiki)','https://tadc.fandom.com/wiki/Beach_Episode/Transcript'),
'EPQ2':('Episode 2 quoted dialogue (TADC Wiki)','https://tadc.fandom.com/wiki/Candy_Carrier_Chaos!'),
'EPQ4':('Episode 4 quoted dialogue (TADC Wiki)','https://tadc.fandom.com/wiki/Fast_Food_Masquerade'),
'WQ':('Wikiquote episode quotes','https://en.wikiquote.org/wiki/The_Amazing_Digital_Circus'),
'TVM':('TVmaze','https://www.tvmaze.com/shows/72128/the-amazing-digital-circus/episodeguide'),
'TVTA':('TV Tropes','https://www.tvtropes.org/pmwiki/pmwiki.php/Awesome/TheAmazingDigitalCircus'),
'TVTR':('TV Tropes recap','https://tvtropes.org/pmwiki/pmwiki.php/Recap/TheAmazingDigitalCircusE6TheyAllGetGuns')})
EPISODE_TEXT={'TR3','TR5','TR6','TR7','EPQ2','EPQ4','WQ'}
Q=[]
for line in open(src,encoding='utf-8'):
    if not line.strip() or line.startswith('#'): continue
    ep,cat,q,a,w,ids=line.rstrip('\n').split('|')
    Q.append({'id':f'tadc-{len(Q)+1:04d}','category':cat,'q':q,'choices':[a]+w.split(';'),'answer':0,'sources':ids.split(','),**({'spoiler':int(ep)} if int(ep) else {}),**({'basis':'episode-text'} if EPISODE_TEXT&set(ids.split(',')) else {})})
json.dump({'id':'tadc','name':'The Amazing Digital Circus','description':'The Glitch Productions web series by Gooseworx.','version':'1.1.0','status':'beta','statusNote':'Some answers rest on fan-made episode transcripts or quotes plus one secondary source.','compiled':'2026-12-30',
 'sources':{k:{'name':a,'url':b} for k,(a,b) in S.items()},'questions':Q},open(out,'w'),ensure_ascii=False,indent=1)
print(len(Q))
