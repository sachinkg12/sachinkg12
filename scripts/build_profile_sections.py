#!/usr/bin/env python3
"""Build responsive research/project rows and the keynote highlight.

All links remain real HTML anchors in README.md; each image has a complete
accessible label. Research and project descriptions come from the existing record.
"""
from html import escape
import json,re,base64
from profile_graphics import ROOT,OUT,text,rect,paragraph,pill,save,INK,MUTED,LINE,WHITE,LEAF,YELLOW,FOREST,MONO,measure


def picture(name, alt, url=None):
    content=f'<picture><source media="(max-width: 600px)" srcset="./assets/profile/{name}-mobile.svg" /><img src="./assets/profile/{name}.svg" width="100%" alt="{escape(alt,quote=True)}" /></picture>'
    return '<p>'+ (f'<a href="{escape(url,quote=True)}">{content}</a>' if url else content) + '</p>'


def replace_section(source, marker, content, table=False):
    start,end=f'<!-- {marker}:start -->',f'<!-- {marker}:end -->'
    block=start+'\n'+content+'\n'+end
    if start in source:
        if end not in source:
            raise ValueError(f'Incomplete {marker} section markers in README.md.')
        return re.sub(re.escape(start)+r'.*?'+re.escape(end),lambda _:block,source,flags=re.S)
    if table:
        titles={'research':'Research — 9 accepted papers','projects':'Open-source work','reviewing':'Reviewing & research service'}
        section=source.index(titles[marker])
        begin=source.index('\n| ',section)+1
        stop=source.index('\n\n',begin)
        return source[:begin]+block+source[stop:]
    heading='## <img src="./assets/profile/icon-speaking.svg" width="28" height="28" alt="" /> Speaking & sessions\n'
    assert heading in source
    return source.replace(heading,heading+'\n'+block+'\n',1)


def research_row(p,index,mobile=False,style=None):
    """One conference-first card for each paper, using the same layout throughout."""
    style=style or {}
    banner_fill=style.get('background',FOREST)
    venue_ink=style.get('venue',YELLOW)
    project_ink=style.get('project',WHITE)
    logos=p.get('banner_logos',[]) if style.get('logos') else []
    width=600 if mobile else 1200
    margin=28 if mobile else 36
    inner=width-2*margin
    venue=p.get('banner_venue',p['display_venue'])
    project=p.get('banner_project',p['name'])
    status=p['status'].title()
    action=p.get('link_label', 'Read paper' if status=='Published' else 'Read arXiv')
    text_width=inner if mobile or not logos else 650
    logo_offset=156 if mobile and logos else 0
    venue_size=22 if mobile else 24
    venue_svg,venue_bottom=paragraph(margin,43+logo_offset,venue,text_width,venue_size,32,venue_ink,500,MONO)
    project_size=min(53 if mobile else 66,(53 if mobile else 66)*text_width/measure(project,53 if mobile else 66,600,'Arial'))
    project_y=venue_bottom+(78 if mobile else 91)
    banner_height=project_y+42
    title_size=26 if mobile else 28
    title_svg,title_bottom=paragraph(margin,banner_height+47,p['title'],inner,title_size,36,INK,600)
    desc_size=25 if mobile else 23
    desc_svg,desc_bottom=paragraph(margin,title_bottom+48,p['focus'],inner,desc_size,34,MUTED)
    venue_line=p['display_venue']+' · '+p['display_track']
    metadata,meta_bottom=paragraph(margin,desc_bottom+45,venue_line,inner,20 if mobile else 19,28,MUTED)
    footer=meta_bottom+28
    height=footer+82
    body=rect(1,1,width-2,height-2,WHITE,LINE,20)
    body+=f'<path d="M21 1H{width-21}Q{width-1} 1 {width-1} 21V{banner_height}H1V21Q1 1 21 1Z" fill="{banner_fill}"/>'
    if logos:
        lx,ly,lw,lh=(margin,18,inner,124) if mobile else (760,22,width-796,banner_height-44)
        body+=rect(lx,ly,lw,lh,WHITE,WHITE,12)
        slot=lw/len(logos)
        for li,filename in enumerate(logos):
            logo=ROOT/filename
            mime='image/jpeg' if logo.suffix.lower() in ['.jpg','.jpeg'] else 'image/png'
            uri='data:'+mime+';base64,'+base64.b64encode(logo.read_bytes()).decode()
            body+=f'<image x="{lx+li*slot+12}" y="{ly+10}" width="{slot-24}" height="{lh-20}" href="{uri}" preserveAspectRatio="xMidYMid meet"/>'
    body+=venue_svg+text(margin,project_y,project,project_size,project_ink,600,'Arial')
    body+=title_svg+desc_svg+metadata
    body+=pill(margin,footer,status,145,40,'#f3f7ed' if status=='Published' else WHITE,FOREST if status=='Published' else INK,'#cad8c5' if status=='Published' else LINE,20)
    action_width=267 if mobile else 275
    action_size=min(22,22*(action_width-28)/measure(action,22))
    body+=pill(width-margin-action_width,footer,action,action_width,40,INK,WHITE,INK,action_size)
    return width,height,body


def project_row(p,index,mobile=False):
    if mobile:
        desc,bottom=paragraph(26,134,p['description'],548,29,40)
        height=bottom+109
        body=rect(1,1,598,height-2,radius=18)
        body+=text(26,37,p['category'],19,MUTED)+text(25,91,p['name'],40,weight=600,family='Arial')+desc
        body+=pill(26,bottom+30,'View code',190,44,INK,WHITE,INK,26)
        return 600,height,body
    desc,bottom=paragraph(28,111,p['description'],790,23,30)
    height=max(178,bottom+30)
    body=rect(1,1,1198,height-2,radius=18)
    body+=text(28,31,p['category'],16,MUTED)+text(27,73,p['name'],34,weight=600,family='Arial')+desc
    body+=pill(935,(height-43)/2,'View code',205,43,INK,WHITE,INK,21)
    return 1200,height,body


def keynote_card(data,mobile=False):
    if mobile:
        title,bottom=paragraph(26,141,data['title'],548,40,50,INK,600,'Arial')
        summary,summary_bottom=paragraph(26,bottom+51,data['summary'],548,29,40,INK)
        height=summary_bottom+111
        body=rect(1,1,598,height-2,LEAF,LEAF,22)
        body+=pill(26,24,'KEYNOTE SPEAKER',236,34,YELLOW,INK,YELLOW,17)
        body+=text(26,91,data['event']+' · '+data['conference_dates'],21,INK)
        body+=title+summary+pill(26,summary_bottom+33,'Conference talk record',300,44,INK,WHITE,INK,25)
        return 600,height,body
    title,bottom=paragraph(34,113,data['title'],850,46,58,INK,600,'Arial')
    summary,summary_bottom=paragraph(34,bottom+43,data['summary'],850,23,32,INK)
    height=summary_bottom+91
    body=rect(1,1,1198,height-2,LEAF,LEAF,22)
    body+=pill(34,24,'KEYNOTE SPEAKER',218,34,YELLOW,INK,YELLOW,17)
    body+=text(278,48,data['event']+' · '+data['conference_dates'],21,INK)
    body+=title+summary+pill(34,summary_bottom+29,'Conference talk record',271,42,INK,WHITE,INK,19)
    body+=f'<g transform="translate(990 116)" stroke="{FOREST}" stroke-width="4" fill="none" stroke-linecap="round"><rect x="0" y="0" width="52" height="90" rx="26"/><path d="M-20 62v12a46 46 0 0 0 92 0V62M26 120v38m-29 0h58"/></g>'
    return 1200,height,body


def build():
    papers=json.loads((OUT/'papers.json').read_text())['papers']
    projects=json.loads((OUT/'projects.json').read_text())
    services=json.loads((OUT/'reviewing.json').read_text())
    keynote=json.loads((OUT/'keynote.json').read_text())
    style_path=OUT/'paper-card-style.json'
    paper_style=json.loads(style_path.read_text()) if style_path.exists() else {}
    research=[]
    for i,p in enumerate(papers):
        name=f'research/paper-{i+1:02d}'
        alt=f"{p.get('banner_venue',p['display_venue'])} · {p.get('banner_project',p['name'])}. {p['title']}. {p['status'].title()}. {p['focus']}"
        for mobile in [False,True]:
            width,height,body=research_row(p,i,mobile,paper_style)
            save(name+('-mobile' if mobile else '')+'.svg',width,height,alt,body)
        research.append(picture(name,alt,p['paper_url']))
    project_cards=[]
    for i,p in enumerate(projects):
        name=f'projects/project-{i+1:02d}'
        alt=f"{p['name']} — {p['category']}. {p['description']} View code."
        for mobile in [False,True]:
            width,height,body=project_row(p,i,mobile)
            save(name+('-mobile' if mobile else '')+'.svg',width,height,alt,body)
        project_cards.append(picture(name,alt,p['code_url']))
    service_blocks=[]
    for service in services:
        content=service['body'].replace('<br><br>','\n\n').replace('<br>',' ')
        content=re.sub(r'<img[^>]+alt="([^"]+)"[^>]*?/>',r'**\1** · ',content)
        service_blocks.append('### '+service['venue']+'\n\n'+service['scope']+'\n\n'+content)
    for mobile in [False,True]:
        width,height,body=keynote_card(keynote,mobile)
        save('keynote-card'+('-mobile' if mobile else '')+'.svg',width,height,keynote['role']+' · '+keynote['event']+' · '+keynote['title']+' · '+keynote['conference_dates'],body)
    readme=(ROOT/'README.md').read_text()
    readme=replace_section(readme,'research','\n\n'.join(research),table=True)
    readme=replace_section(readme,'projects','\n\n'.join(project_cards),table=True)
    readme=replace_section(readme,'reviewing','\n\n'.join(service_blocks),table=True)
    readme=replace_section(readme,'keynote',picture('keynote-card',keynote['role']+' · '+keynote['event']+' · '+keynote['title']+' · '+keynote['conference_dates'],keynote['url']))
    (ROOT/'README.md').write_text(readme)
    print(f'Built {len(papers)} research rows, {len(projects)} project rows and the keynote highlight.')


if __name__=='__main__':
    build()
