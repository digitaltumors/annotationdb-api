import os
from pydantic import BaseModel, Field
from typing import List, Annotated, Optional
from fastapi import APIRouter, HTTPException, Depends, Query, Security
from fastapi.responses import JSONResponse
from sqlalchemy import or_, cast, func
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import selectinload
import pandas as pd
from dotenv import load_dotenv
from models.pubchem import PubchemOutput, CompoundList
from models.tables import CompoundBioAssays, Compounds, CompoundSynonyms
from models.output import OutputFormat
from models.auth import get_optional_api_key
from models.database import get_db_session

# GOLDEN_BIOASSAYS = [
#     485290,
#     1508612,
#     1645840,
#     1645841,
#     1645842,
#     492947,
#     1030,
#     743075,
#     743080,
#     588795,
#     2101,
#     602179,
#     504327,
#     995,
#     493208,
#     1777,
#     1631,
#     743094,
#     651631,
#     504847,
#     1159551,
#     1259242,
#     1259241,
#     743012,
#     1224868,
#     1224880,
#     1346977,
#     743014,
#     1224870,
#     1224872,
#     1224874,
#     1224877,
#     1224885,
#     1224886,
#     743015,
#     1224873,
#     1224887,
#     1224889,
#     1224867,
#     720516,
#     651632,
#     651634,
# ]

# Unique from https://github.com/bhklab/pcba_qc#final-qc-pipeline protein and gene list
GOLDEN_BIOASSAYS = [
	743040,
	743042,
	504706,
	902,
	903,
	904,
	1508623,
	1508624,
	914,
	915,
	1671188,
	1671190,
	1671194,
	924,
	743069,
	624287,
	624288,
	2060322,
	743075,
	624291,
	743079,
	743080,
	624171,
	1454,
	1963823,
	1963824,
	1645870,
	1645876,
	1645877,
	743094,
	1745845,
	1645882,
	1645883,
	1745856,
	1745857,
	720707,
	720709,
	1845191,
	1845192,
	652104,
	652105,
	652106,
	1964107,
	2528,
	995,
	485349,
	1347430,
	651631,
	1347055,
	881,
	651632,
	624246,
	652025,
	686970,
	743035,
	743036
]

load_dotenv(override=True)

print(len(GOLDEN_BIOASSAYS))
print(len(set(GOLDEN_BIOASSAYS)))
print(set(GOLDEN_BIOASSAYS))

router = APIRouter(prefix="/compound", tags=["Compounds"])


@router.get(
    "/many",
    summary="Extract compound data for list of unique identifiers",
    response_model=List[PubchemOutput],
)
async def get_compounds(
    compounds: Annotated[
        list[str],
        Query(
            alias="compound",
            description="Unique compound identifiers such as: compound name, SMILE, inchikey, or pubchem CID (&compound= separated))",
        ),
    ],
    format: OutputFormat = Query(
        OutputFormat.json,
        description="Output format: json",
        # description="Output format: `json` or `csv`."
    ),
    bioassay: bool = Query(
        False,
        description="Toggle to include homo sapien relevant bioassays for queried compound(s)",
    ),
    mechanism: bool = Query(
        False, description="Toggle to include ChEMBL mechanism for queried compound(s)"
    ),
    indication: bool = Query(
        False,
        description="Toggle to include ChEMBL drug indications for queried compound(s)",
    ),
    toxicity: bool = Query(
        False, description="Toggle to include toxicity for queried compound(s)"
    ),
    label: bool = Query(
        False,
        description="Toggle to include the DailyMed drug label (boxed warning, warnings and precautions, adverse reactions) for queried compound(s)",
    ),
    golden_bioassay: bool = Query(
        False,
        description="Toggle to include gold standard bioassays for queried compound(s)",
    ),
    api_key: Optional[str] = Security(get_optional_api_key),
    session=Depends(get_db_session),
):
    if not compounds:
        raise HTTPException(
            status_code=400,
            detail="Need to include at least one compound to get output",
        )

    raw_terms = [c.strip() for c in compounds if c.strip()]

    if not raw_terms:
        raise HTTPException(status_code=400, detail="No valid compound names found.")

    if len(raw_terms) > 250:
        raise HTTPException(
            status_code=413,
            detail="Compound list is too large, please batch identifiers into a list of 250 or less",
        )

    cid_terms: list[int] = []
    inchikey_terms: list[str] = []
    other_terms: list[str] = []

    for term in raw_terms:
        if term.isdigit():
            cid_terms.append(int(term))
            continue

        # InChIKey: 27 chars, second-last char is '-'
        if len(term) == 27 and term[-2] == "-":
            inchikey_terms.append(term.lower())
            continue

        other_terms.append(term.lower())

    cid_terms = list(dict.fromkeys(cid_terms))
    inchikey_terms = list(dict.fromkeys(inchikey_terms))
    other_terms = list(dict.fromkeys(other_terms))

    # functional indexes
    other_terms_255 = [term[:255] for term in other_terms]
    inchikey_terms_27 = [term[:27] for term in inchikey_terms]

    options = []
    if mechanism:
        options.append(selectinload(Compounds.mechanisms))
    if indication:
        options.append(selectinload(Compounds.drug_indications))
    if bioassay:
        bioassays_rel = Compounds.bioassays
        if golden_bioassay:  # only include goldstandard bioassays
            bioassays_rel = bioassays_rel.and_(
                CompoundBioAssays.bioassay_aid.in_(GOLDEN_BIOASSAYS)
            )

        # append the rest of the bioassay data
        options.append(
            selectinload(bioassays_rel).joinedload(
                CompoundBioAssays.bioassay, innerjoin=True
            )
        )

    if toxicity:
        options.append(selectinload(Compounds.toxicity))
        options.append(selectinload(Compounds.diril_toxicity))
        options.append(selectinload(Compounds.dict_rank_toxicity))
    if label:
        options.append(selectinload(Compounds.dailymed_label))

    # match indexed expressions on pubchem_compounds exactly
    title_idx_expr = cast(func.lower(Compounds.title), CHAR(255, charset="utf8mb4"))
    smiles_idx_expr = cast(func.lower(Compounds.smiles), CHAR(255, charset="utf8mb4"))
    mapped_name_idx_expr = cast(
        func.lower(Compounds.mapped_name), CHAR(255, charset="utf8mb4")
    )
    inchikey_idx_expr = cast(
        func.lower(Compounds.inchikey), CHAR(27, charset="utf8mb4")
    )

    # resolve all term types to CIDs
    resolved_cids: set[int] = set(cid_terms)

    try:
        if inchikey_terms_27:
            rows_ik = (
                session.query(Compounds.cid)
                .filter(inchikey_idx_expr.in_(inchikey_terms_27))
                .all()
            )
            resolved_cids.update(r[0] for r in rows_ik)

        if other_terms_255:
            rows_other = (
                session.query(Compounds.cid)
                .filter(
                    or_(
                        title_idx_expr.in_(other_terms_255),
                        smiles_idx_expr.in_(other_terms_255),
                        mapped_name_idx_expr.in_(other_terms_255),
                    )
                )
                .all()
            )
            resolved_cids.update(r[0] for r in rows_other)

            # Batch synonym lookup
            rows_syn = (
                session.query(CompoundSynonyms.pubchem_cid)
                .filter(CompoundSynonyms.synonym.in_(other_terms))
                .all()
            )
            resolved_cids.update(r[0] for r in rows_syn)
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Data retrieval error: {error}")

    if not resolved_cids:
        return []

    # single PK lookup for all resolved CIDs with eager-load
    retry = 0
    while retry < 3:
        try:
            rows = (
                session.query(Compounds)
                .options(*options)
                .filter(Compounds.cid.in_(resolved_cids))
                .all()
            )
            break
        except Exception as error:
            if retry >= 2:
                raise HTTPException(
                    status_code=500, detail=f"Data retrieval error: {error}"
                )
            print(f"retry {retry}: {error}")
            retry += 1

    # Match each compound back to the original query term using already-loaded fields
    term_lower_to_orig = {t.lower(): t for t in raw_terms}
    for c in rows:
        c.query_field = (
            term_lower_to_orig.get(str(c.cid))
            or term_lower_to_orig.get((c.inchikey or "").lower()[:27])
            or term_lower_to_orig.get((c.title or "").lower()[:255])
            or term_lower_to_orig.get((c.smiles or "").lower()[:255])
            or term_lower_to_orig.get((c.mapped_name or "").lower()[:255])
        )

    # Synonym fallback — only query for compounds that didn't match above
    unresolved = [c for c in rows if c.query_field is None]
    if other_terms and unresolved:
        syn_rows = (
            session.query(CompoundSynonyms.pubchem_cid, CompoundSynonyms.synonym)
            .filter(
                CompoundSynonyms.pubchem_cid.in_([c.cid for c in unresolved]),
                CompoundSynonyms.synonym.in_(other_terms),
            )
            .all()
        )
        cid_to_syn = {cid: term_lower_to_orig.get(syn.lower()) for cid, syn in syn_rows}
        for c in unresolved:
            c.query_field = cid_to_syn.get(c.cid)

    if not api_key:
        for c in rows:
            c.atc_code = None

    return rows


@router.get(
    "/all",
    summary="Get names, pubchem cids, smiles, inchikeys, the initial mapped names, and FDA approval status for all compounds in AnnotationDB",
    response_model=List[CompoundList],
)
async def get_compound_identifiers(
    session=Depends(get_db_session),
    # page: int = Query(0, description="The page of compounds you want to view (10,000 compounds per page)"),
):
    retry = 0
    while retry < 3:
        # compound_bottom_range = (page) * 10000
        try:
            rows = (
                session.query(
                    Compounds.title,
                    Compounds.cid,
                    Compounds.smiles,
                    Compounds.inchikey,
                    Compounds.mapped_name,
                    Compounds.fda_approval,
                )
                .distinct()
                # .limit(10000)
                # .offset(compound_bottom_range)
                .all()
            )
            break
        except Exception as error:
            if retry >= 2:
                raise HTTPException(
                    status_code=500, detail=f"Data retrieval error: {error}"
                )
            else:
                print(f"retry {retry}: {error}")
                retry += 1

    result = []
    for row in rows:
        result.append(
            {
                "name": row[0],
                "cid": row[1],
                "smiles": row[2],
                "inchikey": row[3],
                "mapped_name": row[4],
                "fda_approval": bool(row[5]),
            }
        )

    return result


@router.get(
    "/many/streamline",
    summary="[DEPRECATED] Use /compound/many instead",
    description=(
        "/compound/many/streamline is deprecated and no longer returns data. "
        "Please use /compound/many instead."
    ),
    deprecated=True,
    status_code=410,
)
async def get_compounds_streamline_deprecated():
    return JSONResponse(
        status_code=410,
        content={
            "detail": (
                "/compound/many/streamline is deprecated and no longer returns data. "
                "Please use /compound/many instead."
            ),
            "deprecated": True,
            "successor_to_use": "/compound/many",
        },
    )
