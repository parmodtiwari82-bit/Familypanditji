"""North-Indian Ashtakoota Guna Milan (MIT-derived tables; see NOTICE).

Inputs are 0-based rashi and nakshatra indices derived from each chart's sidereal Moon.
This module is deterministic and offline. Tradition-specific lookup tables are pinned
to the upstream panchang 5.4.0 matching tables; see docs/ASHTAKOOT_IMPLEMENTATION_CONTRACT.md.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import isfinite
from typing import Optional

# Rashi indices: Mesha..Meena; graha indices: Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn.
RASHI_VARNA = ("kshatriya","vaishya","shudra","brahmin","kshatriya","vaishya","shudra","brahmin","kshatriya","vaishya","shudra","brahmin")
VARNA_RANK = {"brahmin":4,"kshatriya":3,"vaishya":2,"shudra":1}
RASHI_VASHYA = ("quadruped","quadruped","human","water","wild","human","human","insect","human","quadruped","human","water")
VASHYA_SCORE = (
 (2,0,1,0,1), (0,2,0.5,0,0.5), (1,0.5,2,0,0.5),
 (0,0,0,2,0), (0.5,0.5,0.5,0,2),
)
VASHYA_INDEX = {"quadruped":0,"human":1,"water":2,"wild":3,"insect":4}
NAKSHATRA_YONI = (
 "horse","elephant","sheep","snake","snake","dog","cat","sheep","cat",
 "rat","rat","cow","buffalo","tiger","buffalo","tiger","deer","deer",
 "dog","monkey","mongoose","monkey","lion","horse","lion","cow","elephant",
)
YONI_ANIMALS = ("horse","elephant","sheep","snake","dog","cat","rat","cow","buffalo","tiger","deer","monkey","mongoose","lion")
YONI_SCORE = (
 (4,2,2,3,2,2,2,1,0,1,3,3,2,1),
 (2,4,3,3,2,2,2,2,3,1,2,3,2,0),
 (2,3,4,2,1,2,1,3,3,1,2,0,3,1),
 (3,3,2,4,2,1,1,1,1,2,2,2,0,2),
 (2,2,1,2,4,2,1,2,2,1,0,2,1,1),
 (2,2,2,1,2,4,0,2,2,1,3,3,2,1),
 (2,2,1,1,1,0,4,2,2,2,2,2,1,2),
 (1,2,3,1,2,2,2,4,3,0,3,2,2,1),
 (0,3,3,1,2,2,2,3,4,1,2,2,2,1),
 (1,1,1,2,1,1,2,0,1,4,1,1,2,2),
 (3,2,2,2,0,3,2,3,2,1,4,2,2,1),
 (3,3,0,2,2,3,2,2,2,1,2,4,3,2),
 (2,2,3,0,1,2,1,2,2,2,2,3,4,2),
 (1,0,1,2,1,1,2,1,1,2,1,2,2,4),
)
RASHI_LORD = (2,5,3,1,0,3,5,2,4,6,6,4)
# Maitri values: 1 friend, 0 neutral, -1 enemy.
NAISARGIKA_MAITRI = (
 (0,1,1,0,1,-1,-1),
 (1,0,0,1,0,0,0),
 (1,1,0,-1,1,0,0),
 (1,-1,0,0,0,1,0),
 (1,1,1,-1,0,-1,0),
 (-1,-1,0,1,0,0,1),
 (-1,-1,-1,1,0,1,0),
)
GRAHA_MAITRI_SCORE = ((0,1,0.5),(1,3,4),(0.5,4,5))
NAKSHATRA_GANA = (
 "deva","manushya","rakshasa","manushya","deva","manushya","deva","deva","rakshasa",
 "rakshasa","manushya","manushya","deva","rakshasa","deva","rakshasa","deva","rakshasa",
 "rakshasa","manushya","manushya","deva","rakshasa","rakshasa","manushya","manushya","deva",
)
GANA_INDEX = {"deva":0,"manushya":1,"rakshasa":2}
GANA_SCORE = ((6,5,1),(5,6,0),(1,0,6))
NAKSHATRA_NADI = (
 "adi","madhya","antya","antya","madhya","adi","adi","madhya","antya",
 "antya","madhya","adi","adi","madhya","antya","antya","madhya","adi",
 "adi","madhya","antya","antya","madhya","adi","adi","madhya","antya",
)
INAUSPICIOUS_TARA_REMAINDERS = (3,5,7)
BHAKOOT_DOSHIC_DISTANCES = ((2,12),(12,2),(5,9),(9,5),(6,8),(8,6))
KOTA_NAMES = ("Varna","Vashya","Tara","Yoni","Graha Maitri","Gana","Bhakoot","Nadi")
KOTA_MAX = (1,2,3,4,5,6,7,8)

@dataclass(frozen=True)
class NatalMoon:
    rashi: int
    nakshatra: int
    lagna_rashi: Optional[int] = None
    navamsa_rashi: Optional[int] = None
    nakshatra_pada: Optional[int] = None
    # Exact sidereal Moon longitude from the chart resolver, retained for
    # future degree-sensitive rules. Current published Vashya table remains
    # rashi-category based until a tradition-specific rule is independently pinned.
    sidereal_longitude_degrees: Optional[float] = None

def _validate(m: NatalMoon, label: str) -> None:
    if not isinstance(m, NatalMoon):
        raise TypeError(f"{label} must be a NatalMoon")
    for field, value, upper in (("rashi",m.rashi,12),("nakshatra",m.nakshatra,27)):
        if isinstance(value,bool) or not isinstance(value,int) or not 0 <= value < upper:
            raise ValueError(f"{label}.{field} must be an integer in [0, {upper-1}]")
    for field, value in (("lagna_rashi",m.lagna_rashi),("navamsa_rashi",m.navamsa_rashi)):
        if value is not None and (isinstance(value,bool) or not isinstance(value,int) or not 0 <= value < 12):
            raise ValueError(f"{label}.{field} must be an integer in [0, 11]")
    if m.nakshatra_pada is not None and (isinstance(m.nakshatra_pada,bool) or not isinstance(m.nakshatra_pada,int) or not 1 <= m.nakshatra_pada <= 4):
        raise ValueError(f"{label}.nakshatra_pada must be an integer in [1, 4]")
    if m.sidereal_longitude_degrees is not None:
        longitude = m.sidereal_longitude_degrees
        if isinstance(longitude, bool) or not isinstance(longitude, (int, float)) or not isfinite(longitude) or not 0.0 <= longitude < 360.0:
            raise ValueError(f"{label}.sidereal_longitude_degrees must be a finite number in [0, 360)")
        # A supplied longitude is authoritative input: reject inconsistent derived
        # sign/star/pada metadata rather than silently scoring contradictory data.
        expected_rashi = int(longitude // 30.0)
        expected_nakshatra = min(26, int(longitude / (360.0 / 27.0)))
        expected_pada = min(4, int((longitude % (360.0 / 27.0)) / (360.0 / 108.0)) + 1)
        if m.rashi != expected_rashi:
            raise ValueError(f"{label}.rashi is inconsistent with sidereal_longitude_degrees")
        if m.nakshatra != expected_nakshatra:
            raise ValueError(f"{label}.nakshatra is inconsistent with sidereal_longitude_degrees")
        if m.nakshatra_pada is not None and m.nakshatra_pada != expected_pada:
            raise ValueError(f"{label}.nakshatra_pada is inconsistent with sidereal_longitude_degrees")

def _maitri_index(v: int) -> int:
    return v + 1

def _vashya_group(m: NatalMoon) -> str:
    """Resolve the five Vashya classes, including the 15° sign splits.

    Sagittarius: 0–15° human, 15–30° quadruped.
    Capricorn: 0–15° quadruped, 15–30° water.
    Without a longitude, retain the legacy whole-sign category and disclose
    that reduced precision in the returned explanation.
    """
    if m.sidereal_longitude_degrees is None:
        return RASHI_VASHYA[m.rashi]
    within_sign = m.sidereal_longitude_degrees % 30.0
    if m.rashi == 8:
        return "human" if within_sign < 15.0 else "quadruped"
    if m.rashi == 9:
        return "quadruped" if within_sign < 15.0 else "water"
    return RASHI_VASHYA[m.rashi]

def calculate_ashtakoot(boy: NatalMoon, girl: NatalMoon, *, gana_cancellation: bool = False) -> dict:
    """Return eight koot scores and separately disclosed cancellation records.

    Directional convention: boy/groom is evaluated against girl/bride for Varna,
    Vashya and Gana. The reference-table default does not apply Gana cancellation.
    """
    _validate(boy,"boy"); _validate(girl,"girl")
    if not isinstance(gana_cancellation,bool):
        raise ValueError("gana_cancellation must be boolean")
    cancellations=[]
    bvar, gvar = RASHI_VARNA[boy.rashi], RASHI_VARNA[girl.rashi]
    varna = float(VARNA_RANK[bvar] >= VARNA_RANK[gvar])
    boy_vashya_group, girl_vashya_group = _vashya_group(boy), _vashya_group(girl)
    bv, gv = VASHYA_INDEX[boy_vashya_group], VASHYA_INDEX[girl_vashya_group]
    vashya = VASHYA_SCORE[bv][gv]
    d_bg=((girl.nakshatra-boy.nakshatra+27)%27)+1
    d_gb=((boy.nakshatra-girl.nakshatra+27)%27)+1
    r_bg, r_gb = d_bg%9, d_gb%9
    tara = (1.5 if r_bg not in INAUSPICIOUS_TARA_REMAINDERS else 0) + (1.5 if r_gb not in INAUSPICIOUS_TARA_REMAINDERS else 0)
    by, gy = YONI_ANIMALS.index(NAKSHATRA_YONI[boy.nakshatra]), YONI_ANIMALS.index(NAKSHATRA_YONI[girl.nakshatra])
    yoni = YONI_SCORE[by][gy]
    bl, gl = RASHI_LORD[boy.rashi], RASHI_LORD[girl.rashi]
    if bl == gl:
        maitri=5.0; maitri_desc=f"Same rashi-lord index {bl}"
    else:
        mb, mg = NAISARGIKA_MAITRI[bl][gl], NAISARGIKA_MAITRI[gl][bl]
        maitri=GRAHA_MAITRI_SCORE[_maitri_index(mb)][_maitri_index(mg)]
        maitri_desc=f"Mutual natural friendship values: {mb}, {mg}"
    bg, gg = GANA_INDEX[NAKSHATRA_GANA[boy.nakshatra]], GANA_INDEX[NAKSHATRA_GANA[girl.nakshatra]]
    gana=GANA_SCORE[bg][gg]
    gana_desc=f"{NAKSHATRA_GANA[boy.nakshatra]} ↔ {NAKSHATRA_GANA[girl.nakshatra]}"
    gana_cancelled = False
    if gana_cancellation and gana <= 1:
        if bl == gl or (NAISARGIKA_MAITRI[bl][gl] == 1 and NAISARGIKA_MAITRI[gl][bl] == 1):
            reason="same rashi-lord" if bl == gl else "mutual friendship of rashi-lords"
            gana_cancelled = True
            cancellations.append(f"Gana: {reason} (raw score remains {gana}/6)")
    dist_bg=((girl.rashi-boy.rashi+12)%12)+1
    dist_gb=((boy.rashi-girl.rashi+12)%12)+1
    bhakoot=0.0 if (dist_bg,dist_gb) in BHAKOOT_DOSHIC_DISTANCES else 7.0
    bh_desc=f"Rashi distances ({dist_bg}, {dist_gb})"
    bhakoot_cancelled = False
    if bhakoot == 0:
        reason=None
        if bl == gl: reason="same rashi-lord"
        elif NAISARGIKA_MAITRI[bl][gl] == 1 and NAISARGIKA_MAITRI[gl][bl] == 1: reason="mutual friendship of rashi-lords"
        else:
            if boy.lagna_rashi is not None and girl.lagna_rashi is not None:
                if RASHI_LORD[boy.lagna_rashi] == RASHI_LORD[girl.lagna_rashi]: reason="same lagna-lord"
                elif RASHI_LORD[(boy.lagna_rashi+6)%12] == RASHI_LORD[(girl.lagna_rashi+6)%12]: reason="same 7th-house lord"
            if reason is None and boy.navamsa_rashi is not None and girl.navamsa_rashi is not None and RASHI_LORD[boy.navamsa_rashi] == RASHI_LORD[girl.navamsa_rashi]:
                reason="same Navamsa lord"
        if reason:
            bhakoot_cancelled = True
            cancellations.append(f"Bhakoot: {reason} (raw score remains 0/7)")
    bn, gn = NAKSHATRA_NADI[boy.nakshatra], NAKSHATRA_NADI[girl.nakshatra]
    nadi=0.0 if bn == gn else 8.0
    nadi_desc=f"{bn} ↔ {gn}"
    nadi_cancelled = False
    if nadi == 0:
        # Commonly cited exceptions: same Moon sign with different stars, or
        # same star spanning two Moon signs. Keep the raw 0/8 score unchanged.
        if boy.rashi == girl.rashi and boy.nakshatra != girl.nakshatra:
            nadi_cancelled = True
            cancellations.append("Nadi: same rashi with different nakshatras (raw score remains 0/8)")
        elif boy.nakshatra == girl.nakshatra and boy.rashi != girl.rashi:
            nadi_cancelled = True
            cancellations.append("Nadi: same nakshatra across different rashis (raw score remains 0/8)")
        elif (boy.nakshatra == girl.nakshatra and boy.rashi == girl.rashi
              and boy.nakshatra_pada is not None and girl.nakshatra_pada is not None
              and boy.nakshatra_pada != girl.nakshatra_pada):
            # Different-pada cancellation is accepted by some traditions only;
            # do not silently apply it in the default convention.
            nadi_desc += ", different pada noted; tradition-specific exception not auto-applied"
    values=(varna,vashya,tara,yoni,maitri,gana,bhakoot,nadi)
    descriptions=(
        f"Groom varna {bvar} vs bride varna {gvar}",
        (f"{boy_vashya_group} ↔ {girl_vashya_group}" +
         ("" if boy.sidereal_longitude_degrees is not None and girl.sidereal_longitude_degrees is not None
          else " (whole-sign fallback: longitude unavailable)")),
        f"Groom→bride remainder {r_bg}; bride→groom remainder {r_gb}",
        f"{NAKSHATRA_YONI[boy.nakshatra]} ↔ {NAKSHATRA_YONI[girl.nakshatra]}",
        maitri_desc,gana_desc,bh_desc,nadi_desc,
    )
    koots=[{"name":n,"score":float(s),"max_score":float(mx),"description":d} for n,s,mx,d in zip(KOTA_NAMES,values,KOTA_MAX,descriptions)]
    return {"total_score":sum(values),"max_score":36.0,"koots":koots,"cancellations":cancellations,
            "convention":"north_indian_ashtakoota_panchang_5.4.0_tables",
            "doshas":{"nadi":bn==gn,
                      "bhakoot":(dist_bg,dist_gb) in BHAKOOT_DOSHIC_DISTANCES,
                      "gana":GANA_SCORE[bg][gg] <= 1},
            "parihara":{"nadi_exception_reported":nadi_cancelled,
                        "bhakoot_cancellation_reported":bhakoot_cancelled,
                        "gana_cancellation_reported":gana_cancelled},
            "warnings":["Tradition-specific table set; other Panchang traditions may score differently.",
                        "Guna Milan is one traditional compatibility measure, not a verdict on a marriage."]}
