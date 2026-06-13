"""
DUALOPS.AI — Forensic PDF Report Generator
============================================
Generates professional cyber forensic battle reports using ReportLab.
Called from FastAPI route: POST /api/report/generate
"""

import io
import json
from datetime import datetime
from typing import Dict, List, Optional

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, HRFlowable, PageBreak
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT


# ── DUALOPS COLOR PALETTE ──
RED       = colors.HexColor('#ff1744')
BLUE      = colors.HexColor('#00e5ff')
GREEN     = colors.HexColor('#00e676')
ORANGE    = colors.HexColor('#ff9100')
BG_DARK   = colors.HexColor('#020609')
PANEL     = colors.HexColor('#070d12')
CARD      = colors.HexColor('#0a1520')
BORDER    = colors.HexColor('#0d2535')
DIM       = colors.HexColor('#6a9ab8')
WHITE     = colors.HexColor('#f0f8ff')
YELLOW    = colors.HexColor('#ffe600')


# ── STYLES ──
def get_styles():
    return {
        'title': ParagraphStyle('title',
            fontName='Helvetica-Bold', fontSize=28,
            textColor=WHITE, alignment=TA_CENTER,
            spaceAfter=4, leading=32),

        'subtitle': ParagraphStyle('subtitle',
            fontName='Helvetica', fontSize=10,
            textColor=DIM, alignment=TA_CENTER,
            spaceAfter=20, leading=14),

        'section': ParagraphStyle('section',
            fontName='Helvetica-Bold', fontSize=13,
            textColor=BLUE, spaceBefore=16, spaceAfter=8,
            leading=16, leftIndent=0),

        'body': ParagraphStyle('body',
            fontName='Helvetica', fontSize=9,
            textColor=WHITE, spaceAfter=6,
            leading=14, leftIndent=0),

        'mono': ParagraphStyle('mono',
            fontName='Courier', fontSize=8,
            textColor=GREEN, spaceAfter=4,
            leading=12, leftIndent=8),

        'red_label': ParagraphStyle('red_label',
            fontName='Helvetica-Bold', fontSize=10,
            textColor=RED, spaceAfter=4, leading=13),

        'blue_label': ParagraphStyle('blue_label',
            fontName='Helvetica-Bold', fontSize=10,
            textColor=BLUE, spaceAfter=4, leading=13),

        'winner': ParagraphStyle('winner',
            fontName='Helvetica-Bold', fontSize=22,
            textColor=GREEN, alignment=TA_CENTER,
            spaceBefore=8, spaceAfter=8, leading=26),

        'small': ParagraphStyle('small',
            fontName='Helvetica', fontSize=8,
            textColor=DIM, spaceAfter=3, leading=11),

        'tag': ParagraphStyle('tag',
            fontName='Courier-Bold', fontSize=8,
            textColor=ORANGE, spaceAfter=4, leading=10),
    }


class DualOpsReportGenerator:
    """Generates professional forensic PDF reports for DUALOPS.AI battles."""

    def __init__(self):
        self.styles = get_styles()

    def generate(self, battle_data: Dict) -> bytes:
        """Generate complete battle report PDF. Returns bytes."""
        buf = io.BytesIO()
        doc = SimpleDocTemplate(
            buf,
            pagesize=A4,
            leftMargin=20*mm, rightMargin=20*mm,
            topMargin=18*mm, bottomMargin=18*mm,
            title="DUALOPS.AI Forensic Battle Report",
            author="DUALOPS.AI Platform",
        )

        story = []
        story += self._build_cover(battle_data)
        story.append(PageBreak())
        story += self._build_executive_summary(battle_data)
        story += self._build_agent_profiles(battle_data)
        story += self._build_battle_timeline(battle_data)
        story.append(PageBreak())
        story += self._build_attack_analysis(battle_data)
        story += self._build_defense_analysis(battle_data)
        story += self._build_mitre_mapping(battle_data)
        story += self._build_recommendations(battle_data)
        story += self._build_footer_section(battle_data)

        doc.build(story, onFirstPage=self._draw_page_bg, onLaterPages=self._draw_page_bg)
        return buf.getvalue()

    # ════════════════════════════════
    # PAGE BACKGROUND
    # ════════════════════════════════
    def _draw_page_bg(self, c: canvas.Canvas, doc):
        """Draw dark background and border on every page."""
        w, h = A4
        c.saveState()

        # Dark background
        c.setFillColor(BG_DARK)
        c.rect(0, 0, w, h, fill=1, stroke=0)

        # Top border bar
        c.setFillColor(RED)
        c.rect(0, h-6, w/2, 6, fill=1, stroke=0)
        c.setFillColor(BLUE)
        c.rect(w/2, h-6, w/2, 6, fill=1, stroke=0)

        # Bottom border bar
        c.setFillColor(PANEL)
        c.rect(0, 0, w, 14, fill=1, stroke=0)

        # Page number
        c.setFont('Helvetica', 7)
        c.setFillColor(DIM)
        c.drawString(20*mm, 4*mm, f"DUALOPS.AI // CLASSIFIED FORENSIC REPORT // {datetime.utcnow().strftime('%Y-%m-%d')}")
        c.drawRightString(w-20*mm, 4*mm, f"PAGE {doc.page}")

        # Corner brackets
        c.setStrokeColor(BLUE)
        c.setLineWidth(0.8)
        c.line(15*mm, h-12*mm, 15*mm, h-18*mm)
        c.line(15*mm, h-12*mm, 21*mm, h-12*mm)
        c.setStrokeColor(RED)
        c.line(w-15*mm, h-12*mm, w-15*mm, h-18*mm)
        c.line(w-15*mm, h-12*mm, w-21*mm, h-12*mm)

        c.restoreState()

    # ════════════════════════════════
    # COVER PAGE
    # ════════════════════════════════
    def _build_cover(self, d: Dict) -> list:
        s = self.styles
        story = [Spacer(1, 18*mm)]

        # DUALOPS.AI logo text
        story.append(Paragraph("DUAL // OPS .AI", ParagraphStyle('logo',
            fontName='Helvetica-Bold', fontSize=36,
            textColor=WHITE, alignment=TA_CENTER, spaceAfter=2, leading=44)))

        story.append(Paragraph("DUAL AI OPERATIONS PLATFORM", ParagraphStyle('tagline',
            fontName='Helvetica', fontSize=9,
            textColor=DIM, alignment=TA_CENTER,
            spaceAfter=2, letterSpacing=6, leading=12)))

        story.append(HRFlowable(width="100%", thickness=0.5,
            color=BORDER, spaceAfter=20))

        story.append(Paragraph("FORENSIC BATTLE REPORT", ParagraphStyle('rep',
            fontName='Helvetica-Bold', fontSize=22,
            textColor=BLUE, alignment=TA_CENTER, spaceAfter=4, leading=26)))

        story.append(Paragraph("CLASSIFIED // CYBER INTELLIGENCE DIVISION", ParagraphStyle('cl',
            fontName='Helvetica', fontSize=8,
            textColor=RED, alignment=TA_CENTER,
            spaceAfter=24, leading=11)))

        # Battle ID box
        bid = d.get('battle_id', 'DEMO-000')[:16]
        cover_data = [
            ['BATTLE ID',     bid.upper()],
            ['CLASSIFICATION','TOP SECRET // RESTRICTED'],
            ['DATE',          datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')],
            ['PLATFORM',      'DUALOPS.AI v1.0.0'],
            ['TOTAL ROUNDS',  str(d.get('total_rounds', '—'))],
            ['THREAT LEVEL',  d.get('threat_level', 'HIGH').upper()],
        ]

        tbl = Table(cover_data, colWidths=[55*mm, 100*mm])
        tbl.setStyle(TableStyle([
            ('BACKGROUND',   (0,0),(-1,-1), PANEL),
            ('BACKGROUND',   (0,0),(0,-1),  CARD),
            ('TEXTCOLOR',    (0,0),(0,-1),  BLUE),
            ('TEXTCOLOR',    (1,0),(1,-1),  WHITE),
            ('FONTNAME',     (0,0),(0,-1),  'Helvetica-Bold'),
            ('FONTNAME',     (1,0),(1,-1),  'Courier'),
            ('FONTSIZE',     (0,0),(-1,-1), 9),
            ('GRID',         (0,0),(-1,-1), 0.5, BORDER),
            ('ROWBACKGROUNDS',(0,0),(-1,-1),[PANEL, CARD]),
            ('PADDING',      (0,0),(-1,-1), 8),
            ('ALIGN',        (0,0),(-1,-1), 'LEFT'),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 16*mm))

        # Winner announcement
        winner = d.get('winner', 'draw')
        winner_colors = {'red': RED, 'blue': BLUE, 'draw': ORANGE}
        winner_text   = {'red': '\u25a0 RED TEAM VICTORY', 'blue': '\u25a0 BLUE TEAM VICTORY', 'draw': '\u25c6 TACTICAL DRAW'}
        wc = winner_colors.get(winner, ORANGE)

        story.append(Paragraph(winner_text.get(winner, 'BATTLE COMPLETE'),
            ParagraphStyle('wt', fontName='Helvetica-Bold', fontSize=20,
                textColor=wc, alignment=TA_CENTER, spaceAfter=6, leading=24)))

        summary = d.get('summary', '')
        story.append(Paragraph(summary.upper() if summary else '',
            ParagraphStyle('ws', fontName='Helvetica', fontSize=9,
                textColor=DIM, alignment=TA_CENTER, spaceAfter=16, leading=12)))

        # Score boxes
        score_data = [[
            f"RED SCORE\n{d.get('red_score', 0)}",
            f"ROUNDS\n{d.get('total_rounds', 0)}",
            f"BLUE SCORE\n{d.get('blue_score', 0)}",
        ]]
        stbl = Table(score_data, colWidths=[52*mm, 52*mm, 52*mm])
        stbl.setStyle(TableStyle([
            ('BACKGROUND',  (0,0),(0,0), colors.HexColor('#1a0008')),
            ('BACKGROUND',  (1,0),(1,0), CARD),
            ('BACKGROUND',  (2,0),(2,0), colors.HexColor('#00080f')),
            ('TEXTCOLOR',   (0,0),(0,0), RED),
            ('TEXTCOLOR',   (1,0),(1,0), WHITE),
            ('TEXTCOLOR',   (2,0),(2,0), BLUE),
            ('FONTNAME',    (0,0),(-1,-1), 'Helvetica-Bold'),
            ('FONTSIZE',    (0,0),(-1,-1), 12),
            ('ALIGN',       (0,0),(-1,-1), 'CENTER'),
            ('VALIGN',      (0,0),(-1,-1), 'MIDDLE'),
            ('GRID',        (0,0),(-1,-1), 0.5, BORDER),
            ('PADDING',     (0,0),(-1,-1), 12),
        ]))
        story.append(stbl)
        return story

    # ════════════════════════════════
    # EXECUTIVE SUMMARY
    # ════════════════════════════════
    def _build_executive_summary(self, d: Dict) -> list:
        s = self.styles
        story = [Spacer(1, 4*mm)]
        story.append(Paragraph("01 // EXECUTIVE SUMMARY", s['section']))
        story.append(HRFlowable(width="100%", thickness=0.3, color=BORDER, spaceAfter=8))

        rounds = d.get('rounds', [])
        red_hits    = sum(1 for r in rounds if r.get('red_success'))
        blue_blocks = sum(1 for r in rounds if r.get('blue_success'))
        total       = len(rounds)
        breaches    = sum(1 for r in rounds if r.get('red_success') and not r.get('blue_success'))
        red_dmg     = sum(r.get('red_damage',0) for r in rounds)
        blue_def    = sum(r.get('blue_defense',0) for r in rounds)
        hit_rate    = int((red_hits/total*100)) if total else 0
        block_rate  = int((blue_blocks/total*100)) if total else 0

        ra = d.get('red_agent', {})
        ba = d.get('blue_agent', {})
        red_name = ra.get('name', 'RED-ALPHA')
        blue_name = ba.get('name', 'BLUE-SENTINEL')

        summary_text = (
            f"This report documents a classified AI-vs-AI cybersecurity battle simulation conducted "
            f"on the DUALOPS.AI platform. The engagement consisted of {total} tactical rounds "
            f"between {red_name} (offensive AI) and {blue_name} (defensive AI). "
            f"RED team executed {red_hits} successful attacks out of {total} attempts "
            f"({hit_rate}% success rate), delivering a total damage score of {red_dmg}. "
            f"BLUE team successfully blocked {blue_blocks} attacks ({block_rate}% block rate) "
            f"with a cumulative defense score of {blue_def}. "
            f"A total of {breaches} unmitigated breaches were recorded during the engagement."
        )
        story.append(Paragraph(summary_text, s['body']))
        story.append(Spacer(1, 4*mm))

        # Key metrics table
        metrics = [
            ['METRIC', 'RED TEAM', 'BLUE TEAM'],
            ['Total Actions',    str(total),      str(total)],
            ['Successful Ops',   str(red_hits),   str(blue_blocks)],
            ['Success Rate',     f'{hit_rate}%',  f'{block_rate}%'],
            ['Cumulative Score', str(d.get('red_score',0)), str(d.get('blue_score',0))],
            ['Unmitigated Events', str(breaches),  str(total-breaches)],
        ]
        tbl = Table(metrics, colWidths=[70*mm, 45*mm, 45*mm])
        tbl.setStyle(TableStyle([
            ('BACKGROUND',   (0,0),(-1,0),  CARD),
            ('TEXTCOLOR',    (0,0),(-1,0),  BLUE),
            ('TEXTCOLOR',    (1,1),(1,-1),  RED),
            ('TEXTCOLOR',    (2,1),(2,-1),  BLUE),
            ('TEXTCOLOR',    (0,1),(0,-1),  DIM),
            ('FONTNAME',     (0,0),(-1,0),  'Helvetica-Bold'),
            ('FONTNAME',     (0,1),(-1,-1), 'Courier'),
            ('FONTSIZE',     (0,0),(-1,-1), 8),
            ('GRID',         (0,0),(-1,-1), 0.3, BORDER),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[PANEL, CARD]),
            ('ALIGN',        (1,0),(-1,-1), 'CENTER'),
            ('PADDING',      (0,0),(-1,-1), 7),
        ]))
        story.append(tbl)
        return story

    # ════════════════════════════════
    # AGENT PROFILES
    # ════════════════════════════════
    def _build_agent_profiles(self, d: Dict) -> list:
        s = self.styles
        story = [Spacer(1, 6*mm)]
        story.append(Paragraph("02 // AGENT PROFILES", s['section']))
        story.append(HRFlowable(width="100%", thickness=0.3, color=BORDER, spaceAfter=8))

        ra = d.get('red_agent', {})
        ba = d.get('blue_agent', {})
        red_name = ra.get('name', 'RED-ALPHA')
        blue_name = ba.get('name', 'BLUE-SENTINEL')

        agent_data = [
            ['ATTRIBUTE',        red_name,                       blue_name],
            ['Role',             'Offensive AI Operator',        'Defensive AI Operator'],
            ['Team',             'RED TEAM',                     'BLUE TEAM'],
            ['Skill Level',      str(ra.get('skill_level','—')), str(ba.get('skill_level','—'))],
            ['Final Health',     str(ra.get('health','—')),      str(ba.get('health','—'))],
            ['Final Energy',     str(ra.get('energy','—')),      str(ba.get('energy','—'))],
            ['Final Score',      str(ra.get('score','—')),       str(ba.get('score','—'))],
            ['Actions Taken',    str(ra.get('actions_taken','—')),str(ba.get('actions_taken','—'))],
            ['Final State',      str(ra.get('state','—')).upper(),str(ba.get('state','—')).upper()],
        ]

        tbl = Table(agent_data, colWidths=[60*mm, 55*mm, 55*mm])
        tbl.setStyle(TableStyle([
            ('BACKGROUND',   (0,0),(-1,0),  CARD),
            ('BACKGROUND',   (1,0),(1,0),   colors.HexColor('#1a0008')),
            ('BACKGROUND',   (2,0),(2,0),   colors.HexColor('#00080f')),
            ('TEXTCOLOR',    (0,0),(0,0),   DIM),
            ('TEXTCOLOR',    (1,0),(1,0),   RED),
            ('TEXTCOLOR',    (2,0),(2,0),   BLUE),
            ('TEXTCOLOR',    (0,1),(0,-1),  DIM),
            ('TEXTCOLOR',    (1,1),(1,-1),  colors.HexColor('#ff6680')),
            ('TEXTCOLOR',    (2,1),(2,-1),  colors.HexColor('#66eeff')),
            ('FONTNAME',     (0,0),(-1,0),  'Helvetica-Bold'),
            ('FONTNAME',     (0,1),(-1,-1), 'Courier'),
            ('FONTSIZE',     (0,0),(-1,-1), 8),
            ('GRID',         (0,0),(-1,-1), 0.3, BORDER),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[PANEL, CARD]),
            ('ALIGN',        (1,0),(-1,-1), 'CENTER'),
            ('PADDING',      (0,0),(-1,-1), 7),
        ]))
        story.append(tbl)
        return story

    # ════════════════════════════════
    # BATTLE TIMELINE
    # ════════════════════════════════
    def _build_battle_timeline(self, d: Dict) -> list:
        s = self.styles
        story = [Spacer(1, 6*mm)]
        story.append(Paragraph("03 // BATTLE TIMELINE", s['section']))
        story.append(HRFlowable(width="100%", thickness=0.3, color=BORDER, spaceAfter=8))

        rounds = d.get('rounds', [])
        if not rounds:
            story.append(Paragraph("No round data available.", s['small']))
            return story

        tbl_data = [['RND', 'RED ACTION', 'RESULT', 'BLUE ACTION', 'RESULT', 'NET']]
        for r in rounds:
            rn   = str(r.get('round_number','—'))
            ra   = str(r.get('red_action','—'))[:28]
            rs   = '✓ HIT' if r.get('red_success') else '✗ MISS'
            ba   = str(r.get('blue_action','—'))[:28]
            bs   = '✓ BLOCK' if r.get('blue_success') else '✗ FAIL'
            net  = r.get('net_damage', r.get('red_damage',0)-r.get('blue_defense',0))
            tbl_data.append([rn, ra, rs, ba, bs, str(net)])

        tbl = Table(tbl_data, colWidths=[10*mm, 48*mm, 18*mm, 48*mm, 18*mm, 12*mm])
        style_cmds = [
            ('BACKGROUND',   (0,0),(-1,0),  CARD),
            ('TEXTCOLOR',    (0,0),(-1,0),  BLUE),
            ('FONTNAME',     (0,0),(-1,0),  'Helvetica-Bold'),
            ('FONTNAME',     (0,1),(-1,-1), 'Courier'),
            ('FONTSIZE',     (0,0),(-1,-1), 7),
            ('GRID',         (0,0),(-1,-1), 0.3, BORDER),
            ('ALIGN',        (0,0),(-1,-1), 'CENTER'),
            ('ALIGN',        (1,1),(1,-1),  'LEFT'),
            ('ALIGN',        (3,1),(3,-1),  'LEFT'),
            ('PADDING',      (0,0),(-1,-1), 5),
            ('TEXTCOLOR',    (0,0),(0,-1),  DIM),
        ]
        # Color rows
        for i, r in enumerate(rounds, 1):
            bg = PANEL if i%2==0 else CARD
            style_cmds.append(('BACKGROUND', (0,i),(-1,i), bg))
            if r.get('red_success'):
                style_cmds.append(('TEXTCOLOR', (2,i),(2,i), RED))
            if r.get('blue_success'):
                style_cmds.append(('TEXTCOLOR', (4,i),(4,i), BLUE))

        tbl.setStyle(TableStyle(style_cmds))
        story.append(tbl)
        return story

    # ════════════════════════════════
    # ATTACK ANALYSIS
    # ════════════════════════════════
    def _build_attack_analysis(self, d: Dict) -> list:
        s = self.styles
        story = [Spacer(1, 4*mm)]
        story.append(Paragraph("04 // RED TEAM ATTACK ANALYSIS", s['section']))
        story.append(HRFlowable(width="100%", thickness=0.3, color=BORDER, spaceAfter=8))

        rounds = d.get('rounds', [])
        attacks = {}
        for r in rounds:
            name = r.get('red_action','Unknown')
            if name not in attacks:
                attacks[name] = {'attempts':0,'hits':0,'total_dmg':0}
            attacks[name]['attempts'] += 1
            if r.get('red_success'):
                attacks[name]['hits'] += 1
                attacks[name]['total_dmg'] += r.get('red_damage',0)

        if not attacks:
            story.append(Paragraph("No attack data available.", s['small']))
            return story

        tbl_data = [['TECHNIQUE', 'ATTEMPTS', 'HITS', 'HIT RATE', 'TOTAL DMG', 'AVG DMG']]
        for name, stats in sorted(attacks.items(), key=lambda x: -x[1]['total_dmg']):
            rate = int(stats['hits']/stats['attempts']*100) if stats['attempts'] else 0
            avg  = int(stats['total_dmg']/stats['hits']) if stats['hits'] else 0
            tbl_data.append([
                name[:32], str(stats['attempts']), str(stats['hits']),
                f"{rate}%", str(stats['total_dmg']), str(avg)
            ])

        tbl = Table(tbl_data, colWidths=[60*mm, 20*mm, 15*mm, 20*mm, 22*mm, 17*mm])
        tbl.setStyle(TableStyle([
            ('BACKGROUND',   (0,0),(-1,0),  colors.HexColor('#1a0008')),
            ('TEXTCOLOR',    (0,0),(-1,0),  RED),
            ('FONTNAME',     (0,0),(-1,0),  'Helvetica-Bold'),
            ('FONTNAME',     (0,1),(-1,-1), 'Courier'),
            ('FONTSIZE',     (0,0),(-1,-1), 7.5),
            ('TEXTCOLOR',    (0,1),(-1,-1), WHITE),
            ('TEXTCOLOR',    (4,1),(4,-1),  RED),
            ('GRID',         (0,0),(-1,-1), 0.3, BORDER),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[PANEL, CARD]),
            ('ALIGN',        (1,0),(-1,-1), 'CENTER'),
            ('ALIGN',        (0,1),(0,-1),  'LEFT'),
            ('PADDING',      (0,0),(-1,-1), 6),
        ]))
        story.append(tbl)
        return story

    # ════════════════════════════════
    # DEFENSE ANALYSIS
    # ════════════════════════════════
    def _build_defense_analysis(self, d: Dict) -> list:
        s = self.styles
        story = [Spacer(1, 6*mm)]
        story.append(Paragraph("05 // BLUE TEAM DEFENSE ANALYSIS", s['section']))
        story.append(HRFlowable(width="100%", thickness=0.3, color=BORDER, spaceAfter=8))

        rounds = d.get('rounds', [])
        defenses = {}
        for r in rounds:
            name = r.get('blue_action','Unknown')
            if name not in defenses:
                defenses[name] = {'attempts':0,'blocks':0,'total_def':0}
            defenses[name]['attempts'] += 1
            if r.get('blue_success'):
                defenses[name]['blocks'] += 1
                defenses[name]['total_def'] += r.get('blue_defense',0)

        if not defenses:
            story.append(Paragraph("No defense data available.", s['small']))
            return story

        tbl_data = [['TECHNIQUE', 'DEPLOYED', 'BLOCKS', 'BLOCK RATE', 'TOTAL DEF', 'AVG DEF']]
        for name, stats in sorted(defenses.items(), key=lambda x: -x[1]['total_def']):
            rate = int(stats['blocks']/stats['attempts']*100) if stats['attempts'] else 0
            avg  = int(stats['total_def']/stats['blocks']) if stats['blocks'] else 0
            tbl_data.append([
                name[:32], str(stats['attempts']), str(stats['blocks']),
                f"{rate}%", str(stats['total_def']), str(avg)
            ])

        tbl = Table(tbl_data, colWidths=[60*mm, 20*mm, 15*mm, 22*mm, 22*mm, 15*mm])
        tbl.setStyle(TableStyle([
            ('BACKGROUND',   (0,0),(-1,0),  colors.HexColor('#00080f')),
            ('TEXTCOLOR',    (0,0),(-1,0),  BLUE),
            ('FONTNAME',     (0,0),(-1,0),  'Helvetica-Bold'),
            ('FONTNAME',     (0,1),(-1,-1), 'Courier'),
            ('FONTSIZE',     (0,0),(-1,-1), 7.5),
            ('TEXTCOLOR',    (0,1),(-1,-1), WHITE),
            ('TEXTCOLOR',    (4,1),(4,-1),  BLUE),
            ('GRID',         (0,0),(-1,-1), 0.3, BORDER),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[PANEL, CARD]),
            ('ALIGN',        (1,0),(-1,-1), 'CENTER'),
            ('ALIGN',        (0,1),(0,-1),  'LEFT'),
            ('PADDING',      (0,0),(-1,-1), 6),
        ]))
        story.append(tbl)
        return story

    # ════════════════════════════════
    # MITRE ATT&CK MAPPING
    # ════════════════════════════════
    def _build_mitre_mapping(self, d: Dict) -> list:
        s = self.styles
        story = [Spacer(1, 6*mm)]
        story.append(Paragraph("06 // MITRE ATT&CK FRAMEWORK MAPPING", s['section']))
        story.append(HRFlowable(width="100%", thickness=0.3, color=BORDER, spaceAfter=8))

        mitre_map = {
            'Port Scan (Nmap)':        ('T1046','Discovery','Network Service Discovery'),
            'SQL Injection':           ('T1190','Initial Access','Exploit Public-Facing Application'),
            'Buffer Overflow':         ('T1203','Execution','Exploitation for Client Execution'),
            'Zero-Day Exploit':        ('T1203','Execution','Exploitation for Client Execution'),
            'Privilege Escalation':    ('T1068','Privilege Escalation','Exploitation for Privilege Escalation'),
            'Phishing Email':          ('T1566','Initial Access','Phishing'),
            'Data Exfiltration':       ('T1048','Exfiltration','Exfiltration Over Alternative Protocol'),
            'Rootkit Deployment':      ('T1014','Defense Evasion','Rootkit'),
            'Backdoor Installation':   ('T1543','Persistence','Create/Modify System Process'),
            'SSH Tunneling':           ('T1572','Command & Control','Protocol Tunneling'),
            'Pass the Hash':           ('T1550','Lateral Movement','Use Alternate Authentication Material'),
            'Credential Stuffing':     ('T1110','Credential Access','Brute Force'),
            'DNS Tunneling':           ('T1071','Command & Control','Application Layer Protocol'),
            'DDoS Attack':             ('T1498','Impact','Network Denial of Service'),
            'OSINT Footprinting':      ('T1593','Reconnaissance','Search Open Websites/Domains'),
            'DNS Enumeration':         ('T1018','Discovery','Remote System Discovery'),
            'Banner Grabbing':         ('T1082','Discovery','System Information Discovery'),
            'Cron Job Hijack':         ('T1053','Persistence','Scheduled Task/Job'),
            'XSS Injection':           ('T1059','Execution','Command and Scripting Interpreter'),
        }

        rounds  = d.get('rounds', [])
        used    = set(r.get('red_action','') for r in rounds)
        matched = {k:v for k,v in mitre_map.items() if k in used}

        if not matched:
            story.append(Paragraph("No MITRE mappings available for this battle.", s['small']))
            return story

        tbl_data = [['TECHNIQUE USED', 'MITRE ID', 'TACTIC', 'TECHNIQUE NAME']]
        for tech, (mid, tactic, name) in matched.items():
            tbl_data.append([tech[:30], mid, tactic, name])

        tbl = Table(tbl_data, colWidths=[55*mm, 18*mm, 35*mm, 50*mm])
        tbl.setStyle(TableStyle([
            ('BACKGROUND',   (0,0),(-1,0),  CARD),
            ('TEXTCOLOR',    (0,0),(-1,0),  ORANGE),
            ('FONTNAME',     (0,0),(-1,0),  'Helvetica-Bold'),
            ('FONTNAME',     (0,1),(-1,-1), 'Courier'),
            ('FONTSIZE',     (0,0),(-1,-1), 7.5),
            ('TEXTCOLOR',    (0,1),(0,-1),  WHITE),
            ('TEXTCOLOR',    (1,1),(1,-1),  ORANGE),
            ('TEXTCOLOR',    (2,1),(2,-1),  DIM),
            ('TEXTCOLOR',    (3,1),(3,-1),  colors.HexColor('#aaddee')),
            ('GRID',         (0,0),(-1,-1), 0.3, BORDER),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[PANEL, CARD]),
            ('PADDING',      (0,0),(-1,-1), 6),
        ]))
        story.append(tbl)
        return story

    # ════════════════════════════════
    # RECOMMENDATIONS
    # ════════════════════════════════
    def _build_recommendations(self, d: Dict) -> list:
        s = self.styles
        story = [Spacer(1, 6*mm)]
        story.append(Paragraph("07 // SECURITY RECOMMENDATIONS", s['section']))
        story.append(HRFlowable(width="100%", thickness=0.3, color=BORDER, spaceAfter=8))

        winner = d.get('winner','draw')
        rounds = d.get('rounds',[])
        red_dmg = sum(r.get('red_damage',0) for r in rounds if r.get('red_success'))

        recs = [
            ("PATCH MANAGEMENT",     "Deploy automated patch management to address zero-day vulnerabilities within 24 hours of disclosure. Prioritize CVEs with CVSS score above 7.0."),
            ("NETWORK SEGMENTATION", "Implement micro-segmentation to limit lateral movement. Isolate critical systems in separate security zones with strict ACLs."),
            ("THREAT INTELLIGENCE",  "Integrate real-time threat intelligence feeds into SIEM. Update IOC databases every 4 hours from MISP and OpenCTI platforms."),
            ("INCIDENT RESPONSE",    "Establish a 24/7 SOC with automated playbooks for common attack vectors detected in this simulation."),
            ("ZERO TRUST ARCHITECTURE","Implement Zero Trust model: verify every user, device, and connection. Remove implicit trust from all network segments."),
            ("SECURITY AWARENESS",   "Conduct quarterly red team exercises and tabletop simulations to continuously improve defensive posture."),
        ]

        for title, text in recs:
            story.append(Paragraph(f"▶ {title}", s['tag']))
            story.append(Paragraph(text, s['small']))
            story.append(Spacer(1, 3*mm))

        return story

    # ════════════════════════════════
    # FOOTER SECTION
    # ════════════════════════════════
    def _build_footer_section(self, d: Dict) -> list:
        s = self.styles
        story = [Spacer(1, 6*mm)]
        story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER, spaceAfter=8))

        story.append(Paragraph("REPORT GENERATED BY DUALOPS.AI PLATFORM",
            ParagraphStyle('ft', fontName='Helvetica-Bold', fontSize=8,
                textColor=BLUE, alignment=TA_CENTER, spaceAfter=3, leading=11)))

        story.append(Paragraph(
            f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')} | "
            f"Classification: RESTRICTED | Platform: DUALOPS.AI v1.0.0",
            ParagraphStyle('fs', fontName='Helvetica', fontSize=7,
                textColor=DIM, alignment=TA_CENTER, spaceAfter=3, leading=10)))

        story.append(Paragraph(
            "This report contains sensitive cybersecurity intelligence. "
            "Unauthorized distribution is prohibited.",
            ParagraphStyle('fd', fontName='Helvetica', fontSize=7,
                textColor=colors.HexColor('#2a4a62'), alignment=TA_CENTER, leading=10)))
        return story


# ── QUICK TEST ──
if __name__ == "__main__":
    gen = DualOpsReportGenerator()

    # Sample battle data
    sample = {
        "battle_id": "test-abc123",
        "winner": "blue",
        "summary": "BLUE TEAM WINS — BLUE-SENTINEL successfully defended all attack vectors",
        "red_score": 45,
        "blue_score": 87,
        "total_rounds": 10,
        "threat_level": "HIGH",
        "red_agent":  {"skill_level":60,"health":72,"energy":45,"score":45,"actions_taken":10,"state":"idle"},
        "blue_agent": {"skill_level":55,"health":91,"energy":63,"score":87,"actions_taken":10,"state":"idle"},
        "rounds": [
            {"round_number":1,"red_action":"Port Scan (Nmap)","red_success":False,"red_damage":0,"red_description":"[MITRE T1046] Scanning all open ports","blue_action":"IDS Alert Triggered","blue_success":True,"blue_defense":20,"blue_description":"IDS flagged anomalous traffic","net_damage":-20},
            {"round_number":2,"red_action":"SQL Injection","red_success":True,"red_damage":35,"red_description":"[MITRE T1190] SQL injection on /api/auth","blue_action":"WAF Signature Updated","blue_success":True,"blue_defense":28,"blue_description":"WAF blocking SQLi patterns","net_damage":7},
            {"round_number":3,"red_action":"Buffer Overflow","red_success":True,"red_damage":40,"red_description":"[MITRE T1203] Buffer overflow in kernel","blue_action":"Network Segmentation","blue_success":True,"blue_defense":35,"blue_description":"Isolating compromised subnet","net_damage":5},
            {"round_number":4,"red_action":"Privilege Escalation","red_success":False,"red_damage":0,"red_description":"[MITRE T1068] Exploiting sudo misconfiguration","blue_action":"Rootkit Scanner","blue_success":True,"blue_defense":45,"blue_description":"Deep scan removed kernel rootkit","net_damage":-45},
            {"round_number":5,"red_action":"Data Exfiltration","red_success":True,"red_damage":45,"red_description":"[MITRE T1048] Exfiltrating encrypted data","blue_action":"Firewall Rule Applied","blue_success":False,"blue_defense":0,"blue_description":"Dynamic firewall rule failed","net_damage":45},
        ]
    }

    pdf_bytes = gen.generate(sample)
    with open("/mnt/user-data/outputs/dualops-sample-report.pdf", "wb") as f:
        f.write(pdf_bytes)
    print(f"✅ Sample PDF generated: {len(pdf_bytes):,} bytes")
