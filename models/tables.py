from sqlalchemy import (
    String,
    Float,
    Integer,
    ForeignKey,
    Text,
    Boolean,
    Date,
    DateTime,
    func,
)
from sqlalchemy.dialects.mysql import MEDIUMTEXT
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from datetime import date, datetime


class Base(DeclarativeBase):
    pass


class Compounds(Base):
    __tablename__ = "pubchem_compounds"

    cid: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(Text())
    mapped_name: Mapped[str] = mapped_column(Text())
    molecule_chembl_id: Mapped[str] = mapped_column(String(200), nullable=True)
    molecule_chembl_id_from_synonyms: Mapped[bool] = mapped_column(
        Boolean, default=False
    )
    molecular_formula: Mapped[str] = mapped_column(String(300))
    molecular_weight: Mapped[str] = mapped_column(String(50))
    smiles: Mapped[str] = mapped_column(String(2000))
    # canonical_smiles: Mapped[str] = mapped_column(String(2000))
    # isomeric_smiles: Mapped[str] = mapped_column(String(2000))
    connectivity_smiles: Mapped[str] = mapped_column(String(2000))
    inchi: Mapped[str] = mapped_column(Text())
    inchikey: Mapped[str] = mapped_column(String(28))
    iupac_name: Mapped[str] = mapped_column(Text())
    xlogp: Mapped[float] = mapped_column(Float)
    exact_mass: Mapped[str] = mapped_column(String(150))
    monoisotopic_mass: Mapped[str] = mapped_column(String(150))
    tpsa: Mapped[float] = mapped_column(Float)
    complexity: Mapped[int] = mapped_column(Integer)
    charge: Mapped[int] = mapped_column(Integer)
    h_bond_donor_count: Mapped[int] = mapped_column(Integer)
    h_bond_acceptor_count: Mapped[int] = mapped_column(Integer)
    rotatable_bond_count: Mapped[int] = mapped_column(Integer)
    heavy_atom_count: Mapped[int] = mapped_column(Integer)
    isotope_atom_count: Mapped[int] = mapped_column(Integer)
    atom_stereo_count: Mapped[int] = mapped_column(Integer)
    defined_atom_stereo_count: Mapped[int] = mapped_column(Integer)
    undefined_atom_stereo_count: Mapped[int] = mapped_column(Integer)
    bond_stereo_count: Mapped[int] = mapped_column(Integer)
    defined_bond_stereo_count: Mapped[int] = mapped_column(Integer)
    undefined_bond_stereo_count: Mapped[int] = mapped_column(Integer)
    covalent_unit_count: Mapped[int] = mapped_column(Integer)
    volume_3d: Mapped[float] = mapped_column(Float)
    x_steric_quadrupole_3d: Mapped[float] = mapped_column(Float)
    y_steric_quadrupole_3d: Mapped[float] = mapped_column(Float)
    z_steric_quadrupole_3d: Mapped[float] = mapped_column(Float)
    feature_count_3d: Mapped[int] = mapped_column(Integer)
    feature_acceptor_count_3d: Mapped[int] = mapped_column(Integer)
    feature_donor_count_3d: Mapped[int] = mapped_column(Integer)
    feature_anion_count_3d: Mapped[int] = mapped_column(Integer)
    feature_cation_count_3d: Mapped[int] = mapped_column(Integer)
    feature_ring_count_3d: Mapped[int] = mapped_column(Integer)
    feature_hydrophobe_count_3d: Mapped[int] = mapped_column(Integer)
    conformer_model_rmsd_3d: Mapped[float] = mapped_column(Float)
    effective_rotor_count_3d: Mapped[int] = mapped_column(Integer)
    conformer_count_3d: Mapped[int] = mapped_column(Integer)
    fingerprint_2d: Mapped[str] = mapped_column(Text())
    patent_count: Mapped[int] = mapped_column(Integer)
    patent_family_count: Mapped[int] = mapped_column(Integer)
    literature_count: Mapped[int] = mapped_column(Integer)
    annotation_types: Mapped[str] = mapped_column(Text())
    annotation_type_count: Mapped[int] = mapped_column(Integer)
    chembl_max_phase: Mapped[int] = mapped_column(Integer)
    drug_like: Mapped[bool] = mapped_column(Boolean)
    fda_approval: Mapped[bool] = mapped_column(Boolean)
    atc_code: Mapped[str] = mapped_column(String(7), nullable=True)
    date_added: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    ### ORM layer (fields below don't show up in table but are used in queries later on for convenience)
    synonyms: Mapped[list["CompoundSynonyms"]] = relationship(
        back_populates="compound", cascade="all, delete-orphan"
    )

    mechanisms: Mapped[list["ChemblMechanism"]] = relationship(
        "ChemblMechanism",
        primaryjoin="Compounds.molecule_chembl_id == foreign(ChemblMechanism.molecule_chembl_id)",
        back_populates="compound",
        lazy="noload",
    )

    drug_indications: Mapped[list["ChemblDrugIndication"]] = relationship(
        "ChemblDrugIndication",
        primaryjoin="Compounds.molecule_chembl_id == foreign(ChemblDrugIndication.molecule_chembl_id)",
        back_populates="compound",
        lazy="noload",
    )

    bioassays: Mapped[list["CompoundBioAssays"]] = relationship(
        "CompoundBioAssays",
        back_populates="compound",
        cascade="all, delete-orphan",
        lazy="noload",
    )

    toxicity: Mapped[list["Toxicity"]] = relationship(
        "Toxicity",
        back_populates="compound",
        lazy="noload",
    )

    diril_toxicity: Mapped["DIRIL_Toxicity"] = relationship(
        "DIRIL_Toxicity",
        back_populates="compound",
        lazy="noload",
    )

    dict_rank_toxicity: Mapped["DICT_Rank_Toxicity"] = relationship(
        "DICT_Rank_Toxicity",
        back_populates="compound",
        lazy="noload",
    )

    dailymed_label: Mapped["DailyMedLabel"] = relationship(
        "DailyMedLabel",
        back_populates="compound",
        lazy="noload",
    )


class CompoundSynonyms(Base):
    __tablename__ = "compound_synonyms"

    synonym: Mapped[str] = mapped_column(String(700), primary_key=True)
    pubchem_cid: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("pubchem_compounds.cid", ondelete="CASCADE"),
        primary_key=True,
    )
    source: Mapped[str] = mapped_column(String(50))
    version: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    ### ORM layer (fields below don't show up in table but are used in queries later on for convenience)
    compound: Mapped["Compounds"] = relationship(back_populates="synonyms")


class CompoundBioAssays(Base):
    __tablename__ = "compound_bioassays"

    bioassay_aid: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("bioassays.aid"),
        primary_key=True,
    )
    pubchem_cid: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("pubchem_compounds.cid", ondelete="CASCADE"),
        primary_key=True,
    )
    activity_outcome: Mapped[str] = mapped_column(String(64), nullable=True)
    activity_value: Mapped[float] = mapped_column(Float, nullable=True)
    activity_name: Mapped[str] = mapped_column(String(100), nullable=True)
    target_accession: Mapped[str] = mapped_column(String(255), nullable=True)
    target_geneid: Mapped[str] = mapped_column(String(255), nullable=True)

    # ORM Layer
    compound: Mapped["Compounds"] = relationship(
        "Compounds",
        back_populates="bioassays",
    )
    bioassay: Mapped["BioAssays"] = relationship(
        "BioAssays",
        back_populates="compound_bioassays",
    )

    # Pull assay metadata directly onto each compound-bioassay row
    aid = association_proxy("bioassay", "aid")
    version = association_proxy("bioassay", "version")
    assay_name = association_proxy("bioassay", "assay_name")
    source_name = association_proxy("bioassay", "source_name")
    source_id = association_proxy("bioassay", "source_id")
    description_combined = association_proxy("bioassay", "description_combined")
    protocol_combined = association_proxy("bioassay", "protocol_combined")
    comment_combined = association_proxy("bioassay", "comment_combined")
    activity_outcome_method = association_proxy("bioassay", "activity_outcome_method")
    target_name = association_proxy("bioassay", "target_name")
    target_protein_accession = association_proxy("bioassay", "target_protein_accession")


class BioAssays(Base):
    __tablename__ = "bioassays"

    aid: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )
    version: Mapped[int] = mapped_column(Integer)
    assay_name: Mapped[str] = mapped_column(String(512))
    source_name: Mapped[str] = mapped_column(String(255))
    source_id: Mapped[str] = mapped_column(String(255))
    description_combined: Mapped[str] = mapped_column(Text)
    protocol_combined: Mapped[str] = mapped_column(Text, nullable=True)
    comment_combined: Mapped[str] = mapped_column(Text, nullable=True)
    activity_outcome_method: Mapped[str] = mapped_column(String(1), nullable=True)
    target_name: Mapped[str] = mapped_column(Text, nullable=True)
    target_protein_accession: Mapped[str] = mapped_column(Text, nullable=True)

    compound_bioassays: Mapped[list["CompoundBioAssays"]] = relationship(
        "CompoundBioAssays",
        back_populates="bioassay",
    )


class Toxicity(Base):
    __tablename__ = "toxicity"

    pubchem_cid: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("pubchem_compounds.cid", ondelete="CASCADE"),
        primary_key=True,
    )
    reference_number: Mapped[int] = mapped_column(Integer, nullable=True)
    tox_dataset: Mapped[str] = mapped_column(String(100), primary_key=True)
    dili_severity_grade: Mapped[int] = mapped_column(Integer, nullable=True)
    dili_annotation: Mapped[str] = mapped_column(Text, nullable=True)
    tox_source_url: Mapped[str] = mapped_column(Text)
    hepatotoxicity_likelihood_score: Mapped[str] = mapped_column(Text)
    hepatotoxicity_likelihood_score_reasoning: Mapped[str] = mapped_column(Text)

    compound: Mapped["Compounds"] = relationship(
        "Compounds",
        back_populates="toxicity",
    )


class DIRIL_Toxicity(Base):
    __tablename__ = "diril_toxicity"

    pubchem_cid: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("pubchem_compounds.cid", ondelete="CASCADE"),
        primary_key=True,
    )
    description: Mapped[str] = mapped_column(String(2000))
    product_name: Mapped[str] = mapped_column(String(100))
    product_date: Mapped[str] = mapped_column(String(100))
    product_country: Mapped[str] = mapped_column(String(100))
    label_gong: Mapped[str] = mapped_column(String(50))
    label_shi: Mapped[str] = mapped_column(String(50))
    toxicity: Mapped[str] = mapped_column(String(50))

    compound: Mapped["Compounds"] = relationship(
        "Compounds",
        back_populates="diril_toxicity",
    )

class DICT_Rank_Toxicity(Base):
    __tablename__ = "dict_rank_toxicity"

    pubchem_cid: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("pubchem_compounds.cid", ondelete="CASCADE"),
        primary_key=True,
    )
    trade_name: Mapped[str] = mapped_column(String(200))
    active_ingredients: Mapped[str] = mapped_column(String(100))
    cardiotoxicity: Mapped[str] = mapped_column(String(50))
    label_section: Mapped[str] = mapped_column(String(50))
    dic_severity_level: Mapped[str] = mapped_column(String(50))
    dict_concern: Mapped[str] = mapped_column(String(50))
    keywords: Mapped[str] = mapped_column(String(100))

    compound: Mapped["Compounds"] = relationship(
        "Compounds",
        back_populates="dict_rank_toxicity",
    )


# One DailyMed Structured Product Label (SPL) per compound.
class DailyMedLabel(Base):
    __tablename__ = "dailymed_label"

    pubchem_cid: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("pubchem_compounds.cid", ondelete="CASCADE"),
        primary_key=True,
    )
    molecule_chembl_id: Mapped[str] = mapped_column(String(200), nullable=True)
    # unii was used to map the drug to DailyMed
    unii: Mapped[str] = mapped_column(String(10), nullable=True)
    unii_source: Mapped[str] = mapped_column(String(50))
    search_tier: Mapped[str] = mapped_column(String(50))
    candidate_count: Mapped[int] = mapped_column(Integer)
    # The chosen label (setid links to https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=...)
    setid: Mapped[str] = mapped_column(String(36))
    spl_title: Mapped[str] = mapped_column(Text())
    spl_version: Mapped[int] = mapped_column(Integer)
    published_date: Mapped[date] = mapped_column(Date, nullable=True)
    document_type: Mapped[str] = mapped_column(String(100))
    marketing_category: Mapped[str] = mapped_column(String(100), nullable=True)
    application_number: Mapped[str] = mapped_column(String(50), nullable=True)
    active_moiety_uniis: Mapped[str] = mapped_column(String(200), nullable=True)
    is_single_ingredient: Mapped[bool] = mapped_column(Boolean)
    label_format: Mapped[str] = mapped_column(String(20))
    # Label sections as plain text. MEDIUMTEXT because some sections exceed TEXT's 64KB limit
    boxed_warning: Mapped[str] = mapped_column(MEDIUMTEXT, nullable=True)
    warnings_and_precautions: Mapped[str] = mapped_column(MEDIUMTEXT, nullable=True)
    adverse_reactions: Mapped[str] = mapped_column(MEDIUMTEXT, nullable=True)

    compound: Mapped["Compounds"] = relationship(
        "Compounds",
        back_populates="dailymed_label",
    )


# https://www.ebi.ac.uk/chembl/api/data/drug/schema?format=json
# class ChemblDrugData(Base):
#     __tablename__ = "chembl_drug_data"

#     molecule_chembl_id: Mapped[str] = mapped_column(
#         String(200), ForeignKey("compounds.molecule_chembl_id", ondelete="CASCADE")
#     )
#     chirality: Mapped[int] = mapped_column(Integer)
#     alogp: Mapped[float] = mapped_column(Float)
#     aromatic_rings: Mapped[int] = mapped_column(Integer)
#     full_molformula: Mapped[str] = mapped_column(String(30))
#     full_mwt: Mapped[float] = mapped_column(Float)
#     hba: Mapped[int] = mapped_column(Integer)
#     hbd: Mapped[int] = mapped_column(Integer)
#     heavy_atoms: Mapped[int] = mapped_column(Integer)
#     mw_freebase: Mapped[float] = mapped_column(Float)
#     np_likeness_score: Mapped[float] = mapped_column(Float)
#     num_ro5_violations: Mapped[int] = mapped_column(Integer)
#     psa: Mapped[float] = mapped_column(Float)
#     qed_weighted: Mapped[float] = mapped_column(Float)
#     ro3_pass: Mapped[str] = mapped_column(String(10))
#     rtb: Mapped[int] = mapped_column(Integer)


# https://www.ebi.ac.uk/chembl/api/data/mechanism/schema?format=json
class Substances(Base):
    __tablename__ = "substances"

    sid: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    mapped_name: Mapped[str] = mapped_column(String(200))
    molecule_chembl_id: Mapped[str] = mapped_column(
        String(200), unique=True, nullable=True
    )
    chembl_max_phase: Mapped[int] = mapped_column(Integer)

    synonyms: Mapped[list["SubstanceSynonyms"]] = relationship(
        back_populates="substance", cascade="all, delete-orphan"
    )

    mechanisms: Mapped[list["ChemblMechanism"]] = relationship(
        "ChemblMechanism",
        primaryjoin="Substances.molecule_chembl_id == foreign(ChemblMechanism.molecule_chembl_id)",
        back_populates="substance",
        lazy="noload",
    )

    drug_indications: Mapped[list["ChemblDrugIndication"]] = relationship(
        "ChemblDrugIndication",
        primaryjoin="Substances.molecule_chembl_id == foreign(ChemblDrugIndication.molecule_chembl_id)",
        back_populates="substance",
        lazy="noload",
    )

    toxicity: Mapped[list["SubstanceToxicity"]] = relationship(
        "SubstanceToxicity",
        back_populates="substance",
        lazy="noload",
    )


class SubstanceSynonyms(Base):
    __tablename__ = "substance_synonyms"

    synonym: Mapped[str] = mapped_column(String(700), primary_key=True)
    sid: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("substances.sid", ondelete="CASCADE"),
        primary_key=True,
    )
    # source: Mapped[str] = mapped_column(String(50))
    version: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    ### ORM layer (fields below don't show up in table but are used in queries later on for convenience)
    substance: Mapped["Substances"] = relationship(back_populates="synonyms")


class SubstanceToxicity(Base):
    __tablename__ = "substance_toxicity"

    sid: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("substances.sid", ondelete="CASCADE"),
        primary_key=True,
    )
    reference_number: Mapped[int] = mapped_column(Integer, nullable=True)
    tox_dataset: Mapped[str] = mapped_column(String(100), primary_key=True)
    dili_severity_grade: Mapped[int] = mapped_column(Integer, nullable=True)
    dili_annotation: Mapped[str] = mapped_column(Text, nullable=True)
    tox_source_url: Mapped[str] = mapped_column(Text)
    hepatotoxicity_likelihood_score: Mapped[str] = mapped_column(Text)
    hepatotoxicity_likelihood_score_reasoning: Mapped[str] = mapped_column(Text)

    substance: Mapped["Substances"] = relationship(
        "Substances",
        back_populates="toxicity",
    )


class ChemblMechanism(Base):
    __tablename__ = "chembl_mechanism"

    molecule_chembl_id: Mapped[str] = mapped_column(
        String(200),
        primary_key=True,
    )
    parent_molecule_chembl_id: Mapped[str] = mapped_column(String(200), nullable=True)
    child_molecule_chembl_id: Mapped[str] = mapped_column(String(200), nullable=True)
    action_type: Mapped[str] = mapped_column(String(30))
    binding_site_comment: Mapped[str] = mapped_column(String(30))
    mechanism_of_action: Mapped[str] = mapped_column(Text())
    mechanism_comment: Mapped[str] = mapped_column(Text())
    direct_interaction: Mapped[int] = mapped_column(Integer)
    disease_efficacy: Mapped[int] = mapped_column(Integer)
    max_phase: Mapped[int] = mapped_column(Integer)
    mec_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )
    mechanism_refs: Mapped[str] = mapped_column(Text())
    molecular_mechanism: Mapped[int] = mapped_column(Integer)
    record_id: Mapped[int] = mapped_column(Integer)
    selectivity_comment: Mapped[str] = mapped_column(Text())
    site_id: Mapped[str] = mapped_column(Text())
    target_chembl_id: Mapped[str] = mapped_column(String(30))
    target_name: Mapped[str] = mapped_column(Text())
    prodrug: Mapped[bool] = mapped_column(Boolean)
    parent_prodrug: Mapped[bool] = mapped_column(Boolean)
    # Fields below are extracted from the variant sequence object
    variant_sequence_accession: Mapped[str] = mapped_column(String(50))
    variant_sequence_isoform: Mapped[int] = mapped_column(Integer)
    variant_sequence_mutation: Mapped[str] = mapped_column(String(50))
    variant_sequence_organism: Mapped[str] = mapped_column(String(50))
    variant_sequence_sequence: Mapped[str] = mapped_column(Text())
    variant_sequence_tax_id: Mapped[int] = mapped_column(Integer)
    variant_sequence_version: Mapped[int] = mapped_column(Integer)
    # activity_id: Mapped[str] = mapped_column(String(15))
    source: Mapped[str] = mapped_column(String(15))
    inferred_from_parent: Mapped[bool] = mapped_column(Boolean)
    inferred_from_child: Mapped[bool] = mapped_column(Boolean, default=False)

    compound: Mapped["Compounds"] = relationship(
        "Compounds",
        primaryjoin="foreign(ChemblMechanism.molecule_chembl_id) == Compounds.molecule_chembl_id",
        back_populates="mechanisms",
    )

    substance: Mapped["Substances"] = relationship(
        "Substances",
        primaryjoin="foreign(ChemblMechanism.molecule_chembl_id) == Substances.molecule_chembl_id",
        back_populates="mechanisms",
    )


class ChemblDrugIndication(Base):
    __tablename__ = "chembl_drug_indication"

    molecule_chembl_id: Mapped[str] = mapped_column(
        String(200),
        primary_key=True,
    )
    parent_molecule_chembl_id: Mapped[str] = mapped_column(String(200), nullable=True)
    child_molecule_chembl_id: Mapped[str] = mapped_column(String(200), nullable=True)
    drugind_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    max_phase_for_ind: Mapped[str] = mapped_column(String(50), nullable=True)
    mesh_id: Mapped[str] = mapped_column(String(50))
    mesh_heading: Mapped[str] = mapped_column(String(200))
    efo_id: Mapped[str] = mapped_column(String(50), nullable=True)
    efo_term: Mapped[str] = mapped_column(String(200), nullable=True)
    clinical_trials_ref_ids: Mapped[str] = mapped_column(Text(), nullable=True)
    daily_med_ref_ids: Mapped[str] = mapped_column(Text(), nullable=True)
    ema_ref_ids: Mapped[str] = mapped_column(Text(), nullable=True)
    fda_ref_ids: Mapped[str] = mapped_column(Text(), nullable=True)
    usan_ref_ids: Mapped[str] = mapped_column(Text(), nullable=True)
    inn_ref_ids: Mapped[str] = mapped_column(Text(), nullable=True)
    inferred_from_parent: Mapped[bool] = mapped_column(Boolean, default=False)
    inferred_from_child: Mapped[bool] = mapped_column(Boolean, default=False)

    compound: Mapped["Compounds"] = relationship(
        "Compounds",
        primaryjoin="foreign(ChemblDrugIndication.molecule_chembl_id) == Compounds.molecule_chembl_id",
        back_populates="drug_indications",
    )

    substance: Mapped["Substances"] = relationship(
        "Substances",
        primaryjoin="foreign(ChemblDrugIndication.molecule_chembl_id) == Substances.molecule_chembl_id",
        back_populates="drug_indications",
    )


class AntibodyDrugConjugates(Base):
    __tablename__ = "antibody_drug_conjugates"

    # Core ADC Required Identifiers (always present)
    adc_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    adc_drug_name: Mapped[str] = mapped_column(String(255))
    adc_name: Mapped[str] = mapped_column(String(255))
    adc_phase: Mapped[str] = mapped_column(String(50))
    adc_drug_status: Mapped[str] = mapped_column(String(255))
    adc_detail_url: Mapped[str] = mapped_column(String(255))

    adc_brand_name: Mapped[str] = mapped_column(String(255), nullable=True)
    adc_synonyms: Mapped[str] = mapped_column(Text(), nullable=True)
    adc_organization: Mapped[str] = mapped_column(Text(), nullable=True)
    adc_drug_to_antibody_ratio: Mapped[str] = mapped_column(String(50), nullable=True)
    adc_structure: Mapped[str] = mapped_column(Text(), nullable=True)
    adc_therapeutic_target: Mapped[str] = mapped_column(String(255), nullable=True)
    adc_conjugate_type: Mapped[str] = mapped_column(Text(), nullable=True)
    adc_combination_type: Mapped[str] = mapped_column(Text(), nullable=True)
    adc_special_approvals: Mapped[str] = mapped_column(Text(), nullable=True)
    adc_pubchem_sid: Mapped[int] = mapped_column(Integer, nullable=True)
    adc_drugbank_id: Mapped[str] = mapped_column(String(50), nullable=True)
    adc_chembl_id: Mapped[str] = mapped_column(String(50), nullable=True)
    adc_drugmap_id: Mapped[str] = mapped_column(String(50), nullable=True)
    adc_ttd_id: Mapped[str] = mapped_column(String(50), nullable=True)
    adc_dresis_id: Mapped[str] = mapped_column(String(50), nullable=True)
    adc_chebi_id: Mapped[str] = mapped_column(String(50), nullable=True)
    adc_absorption: Mapped[str] = mapped_column(Text(), nullable=True)
    adc_distribution: Mapped[str] = mapped_column(Text(), nullable=True)
    adc_metabolism: Mapped[str] = mapped_column(Text(), nullable=True)
    adc_elimination: Mapped[str] = mapped_column(Text(), nullable=True)
    adc_toxicity: Mapped[str] = mapped_column(Text(), nullable=True)

    antibody_name: Mapped[str] = mapped_column(String(255))
    antibody_id: Mapped[str] = mapped_column(String(50), nullable=True)
    antibody_organization: Mapped[str] = mapped_column(Text(), nullable=True)
    antibody_indication: Mapped[str] = mapped_column(Text(), nullable=True)
    antibody_synonyms: Mapped[str] = mapped_column(Text(), nullable=True)
    antibody_type: Mapped[str] = mapped_column(String(100), nullable=True)
    antibody_subtype: Mapped[str] = mapped_column(String(100), nullable=True)
    antibody_antigen_name: Mapped[str] = mapped_column(String(255), nullable=True)
    antibody_chembl_id: Mapped[str] = mapped_column(String(50), nullable=True)
    antibody_drugbank_id: Mapped[str] = mapped_column(String(50), nullable=True)
    antibody_drug_central_id: Mapped[str] = mapped_column(String(50), nullable=True)
    antibody_pdb_id: Mapped[str] = mapped_column(Text(), nullable=True)
    antibody_approval_date: Mapped[str] = mapped_column(String(50), nullable=True)
    antibody_brand_name: Mapped[str] = mapped_column(String(255), nullable=True)
    antibody_heavy_chain_sequence: Mapped[str] = mapped_column(Text(), nullable=True)
    antibody_heavy_chain_variable_domain: Mapped[str] = mapped_column(
        Text(), nullable=True
    )
    antibody_heavy_chain_constant_domain_1: Mapped[str] = mapped_column(
        Text(), nullable=True
    )
    antibody_heavy_chain_constant_domain_2: Mapped[str] = mapped_column(
        Text(), nullable=True
    )
    antibody_heavy_chain_constant_domain_3: Mapped[str] = mapped_column(
        Text(), nullable=True
    )
    antibody_heavy_chain_hinge_region: Mapped[str] = mapped_column(
        Text(), nullable=True
    )
    antibody_heavy_chain_cdr_1: Mapped[str] = mapped_column(Text(), nullable=True)
    antibody_heavy_chain_cdr_2: Mapped[str] = mapped_column(Text(), nullable=True)
    antibody_heavy_chain_cdr_3: Mapped[str] = mapped_column(Text(), nullable=True)
    antibody_light_chain_sequence: Mapped[str] = mapped_column(Text(), nullable=True)
    antibody_light_chain_variable_domain: Mapped[str] = mapped_column(
        Text(), nullable=True
    )
    antibody_light_chain_constant_domain: Mapped[str] = mapped_column(
        Text(), nullable=True
    )
    antibody_light_chain_cdr_1: Mapped[str] = mapped_column(Text(), nullable=True)
    antibody_light_chain_cdr_2: Mapped[str] = mapped_column(Text(), nullable=True)
    antibody_light_chain_cdr_3: Mapped[str] = mapped_column(Text(), nullable=True)

    payload_name: Mapped[str] = mapped_column(String(300))
    payload_id: Mapped[str] = mapped_column(String(50), nullable=True)
    payload_synonyms: Mapped[str] = mapped_column(Text(), nullable=True)
    payload_targets: Mapped[str] = mapped_column(Text(), nullable=True)
    payload_structure: Mapped[str] = mapped_column(Text(), nullable=True)
    payload_formula: Mapped[str] = mapped_column(String(255), nullable=True)
    payload_isosmiles: Mapped[str] = mapped_column(Text(), nullable=True)
    payload_pubchem_cid: Mapped[int] = mapped_column(Integer, nullable=True)
    payload_inchi: Mapped[str] = mapped_column(Text(), nullable=True)
    payload_inchikey: Mapped[str] = mapped_column(String(255), nullable=True)
    payload_iupac_name: Mapped[str] = mapped_column(Text(), nullable=True)
    payload_pharmaceutical_properties: Mapped[str] = mapped_column(
        Text(), nullable=True
    )

    linker_name: Mapped[str] = mapped_column(String(255))
    linker_id: Mapped[str] = mapped_column(String(50), nullable=True)
    linker_type: Mapped[str] = mapped_column(String(255), nullable=True)
    linker_antibody_linker_relation: Mapped[str] = mapped_column(
        String(255), nullable=True
    )
    linker_structure: Mapped[str] = mapped_column(Text(), nullable=True)
    linker_formula: Mapped[str] = mapped_column(String(255), nullable=True)
    linker_isosmiles: Mapped[str] = mapped_column(Text(), nullable=True)
    linker_pubchem_cid: Mapped[int] = mapped_column(Integer, nullable=True)
    linker_inchi: Mapped[str] = mapped_column(Text(), nullable=True)
    linker_inchikey: Mapped[str] = mapped_column(String(255), nullable=True)
    linker_iupac_name: Mapped[str] = mapped_column(Text(), nullable=True)
    linker_pharmaceutical_properties: Mapped[str] = mapped_column(Text(), nullable=True)

    antigen_id: Mapped[str] = mapped_column(String(50), nullable=True)
    antigen_name: Mapped[str] = mapped_column(String(255), nullable=True)
    antigen_gene_name: Mapped[str] = mapped_column(String(100), nullable=True)
    antigen_gene_id: Mapped[str] = mapped_column(String(50), nullable=True)
    antigen_uniprot_entry: Mapped[str] = mapped_column(String(255), nullable=True)
    antigen_hgnc_id: Mapped[str] = mapped_column(String(255), nullable=True)
    antigen_kegg_id: Mapped[str] = mapped_column(String(255), nullable=True)
    antigen_family: Mapped[str] = mapped_column(Text(), nullable=True)
    antigen_function: Mapped[str] = mapped_column(Text(), nullable=True)
    antigen_sequence: Mapped[str] = mapped_column(Text(), nullable=True)
    antigen_synonym: Mapped[str] = mapped_column(Text(), nullable=True)

    target_id: Mapped[str] = mapped_column(String(50), nullable=True)
    target_name: Mapped[str] = mapped_column(String(255), nullable=True)
    target_gene_name: Mapped[str] = mapped_column(String(100), nullable=True)
    target_gene_id: Mapped[str] = mapped_column(String(50), nullable=True)
    target_uniprot_entry: Mapped[str] = mapped_column(String(255), nullable=True)
    target_hgnc_id: Mapped[str] = mapped_column(String(50), nullable=True)
    target_kegg_id: Mapped[str] = mapped_column(String(50), nullable=True)
    target_family: Mapped[str] = mapped_column(Text(), nullable=True)
    target_function: Mapped[str] = mapped_column(Text(), nullable=True)
    target_sequence: Mapped[str] = mapped_column(Text(), nullable=True)
    target_synonym: Mapped[str] = mapped_column(Text(), nullable=True)

    indications: Mapped[list["AdcIndications"]] = relationship(
        "AdcIndications",
        back_populates="adc",
        cascade="all, delete-orphan",
        lazy="noload",
    )

    cell_line_activity_data: Mapped[list["AdcCellLineActivityData"]] = relationship(
        "AdcCellLineActivityData",
        back_populates="adc",
        cascade="all, delete-orphan",
        lazy="noload",
    )

    human_clinical_activity_data: Mapped[list["AdcHumanClinicalActivityData"]] = (
        relationship(
            "AdcHumanClinicalActivityData",
            back_populates="adc",
            cascade="all, delete-orphan",
            lazy="noload",
        )
    )

    patient_derived_xenograft_model_activity_data: Mapped[
        list["AdcPatientDerivedXenograftModelActivityData"]
    ] = relationship(
        "AdcPatientDerivedXenograftModelActivityData",
        back_populates="adc",
        cascade="all, delete-orphan",
        lazy="noload",
    )

    cell_line_derived_xenograft_model_activity_data: Mapped[
        list["AdcCellLineDerivedXenograftModelActivityData"]
    ] = relationship(
        "AdcCellLineDerivedXenograftModelActivityData",
        back_populates="adc",
        cascade="all, delete-orphan",
        lazy="noload",
    )

    model_organism_activity_data: Mapped[list["AdcModelOrganismActivityData"]] = (
        relationship(
            "AdcModelOrganismActivityData",
            back_populates="adc",
            cascade="all, delete-orphan",
            lazy="noload",
        )
    )


class AdcIndications(Base):
    __tablename__ = "adc_indications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    adc_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("antibody_drug_conjugates.adc_id")
    )
    disease_name: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(100))
    trial_ids: Mapped[str] = mapped_column(Text(), nullable=True)
    approval_year: Mapped[str] = mapped_column(String(10), nullable=True)
    document: Mapped[str] = mapped_column(String(100), nullable=True)
    link: Mapped[str] = mapped_column(Text(), nullable=True)

    adc: Mapped["AntibodyDrugConjugates"] = relationship(
        "AntibodyDrugConjugates",
        back_populates="indications",
    )


# ADCdb activity data ("Full List of Activity Data" on each ADC page), one table per level.
# activity_id is the ADCdb experiment ID (e.g. ADCC009855), unique across all ADCs, so it is the primary key.
# value combines qualifier, number and units (e.g. "> 100 nM"); multiple values are "; " separated.
# cellosaurus_id links to cellosaurus_cell_lines without a DB constraint, since not every
# ADCdb cell line is guaranteed to be in our Cellosaurus table.


class AdcCellLineActivityData(Base):
    __tablename__ = "adc_cell_line_activity_data"

    activity_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    adc_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("antibody_drug_conjugates.adc_id")
    )
    standard_type: Mapped[str] = mapped_column(Text(), nullable=True)
    value: Mapped[str] = mapped_column(String(255), nullable=True)
    expression: Mapped[str] = mapped_column(Text(), nullable=True)
    method_description: Mapped[str] = mapped_column(Text(), nullable=True)
    in_vitro_disease: Mapped[str] = mapped_column(Text(), nullable=True)
    in_vitro_cell_line: Mapped[str] = mapped_column(Text(), nullable=True)
    cellosaurus_id: Mapped[str] = mapped_column(String(255), nullable=True)
    cellosaurus_link: Mapped[str] = mapped_column(Text(), nullable=True)

    adc: Mapped["AntibodyDrugConjugates"] = relationship(
        "AntibodyDrugConjugates",
        back_populates="cell_line_activity_data",
    )

    cell_line: Mapped["CellLines"] = relationship(
        "CellLines",
        primaryjoin="foreign(AdcCellLineActivityData.cellosaurus_id) == CellLines.accession",
        viewonly=True,
        lazy="noload",
    )


class AdcHumanClinicalActivityData(Base):
    __tablename__ = "adc_human_clinical_activity_data"

    activity_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    adc_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("antibody_drug_conjugates.adc_id")
    )
    standard_type: Mapped[str] = mapped_column(Text(), nullable=True)
    value: Mapped[str] = mapped_column(String(255), nullable=True)
    expression: Mapped[str] = mapped_column(Text(), nullable=True)
    patients_enrolled: Mapped[str] = mapped_column(Text(), nullable=True)
    administration_dosage: Mapped[str] = mapped_column(Text(), nullable=True)
    nct_number: Mapped[str] = mapped_column(String(50), nullable=True)
    nct_link: Mapped[str] = mapped_column(Text(), nullable=True)
    clinical_status: Mapped[str] = mapped_column(String(100), nullable=True)
    clinical_description: Mapped[str] = mapped_column(Text(), nullable=True)
    primary_endpoint: Mapped[str] = mapped_column(Text(), nullable=True)
    other_endpoint: Mapped[str] = mapped_column(Text(), nullable=True)

    adc: Mapped["AntibodyDrugConjugates"] = relationship(
        "AntibodyDrugConjugates",
        back_populates="human_clinical_activity_data",
    )


class AdcPatientDerivedXenograftModelActivityData(Base):
    __tablename__ = "adc_patient_derived_xenograft_model_activity_data"

    activity_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    adc_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("antibody_drug_conjugates.adc_id")
    )
    standard_type: Mapped[str] = mapped_column(Text(), nullable=True)
    value: Mapped[str] = mapped_column(String(255), nullable=True)
    expression: Mapped[str] = mapped_column(Text(), nullable=True)
    method_description: Mapped[str] = mapped_column(Text(), nullable=True)
    in_vivo_model: Mapped[str] = mapped_column(Text(), nullable=True)

    adc: Mapped["AntibodyDrugConjugates"] = relationship(
        "AntibodyDrugConjugates",
        back_populates="patient_derived_xenograft_model_activity_data",
    )


class AdcCellLineDerivedXenograftModelActivityData(Base):
    __tablename__ = "adc_cell_line_derived_xenograft_model_activity_data"

    activity_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    adc_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("antibody_drug_conjugates.adc_id")
    )
    standard_type: Mapped[str] = mapped_column(Text(), nullable=True)
    value: Mapped[str] = mapped_column(String(255), nullable=True)
    expression: Mapped[str] = mapped_column(Text(), nullable=True)
    method_description: Mapped[str] = mapped_column(Text(), nullable=True)
    in_vivo_model: Mapped[str] = mapped_column(Text(), nullable=True)
    in_vitro_disease: Mapped[str] = mapped_column(Text(), nullable=True)
    in_vitro_cell_line: Mapped[str] = mapped_column(Text(), nullable=True)
    cellosaurus_id: Mapped[str] = mapped_column(String(255), nullable=True)
    cellosaurus_link: Mapped[str] = mapped_column(Text(), nullable=True)

    adc: Mapped["AntibodyDrugConjugates"] = relationship(
        "AntibodyDrugConjugates",
        back_populates="cell_line_derived_xenograft_model_activity_data",
    )

    cell_line: Mapped["CellLines"] = relationship(
        "CellLines",
        primaryjoin="foreign(AdcCellLineDerivedXenograftModelActivityData.cellosaurus_id) == CellLines.accession",
        viewonly=True,
        lazy="noload",
    )


class AdcModelOrganismActivityData(Base):
    __tablename__ = "adc_model_organism_activity_data"

    activity_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    adc_id: Mapped[str] = mapped_column(
        String(50), ForeignKey("antibody_drug_conjugates.adc_id")
    )
    standard_type: Mapped[str] = mapped_column(Text(), nullable=True)
    value: Mapped[str] = mapped_column(String(255), nullable=True)
    expression: Mapped[str] = mapped_column(Text(), nullable=True)
    method_description: Mapped[str] = mapped_column(Text(), nullable=True)
    in_vivo_model: Mapped[str] = mapped_column(Text(), nullable=True)

    adc: Mapped["AntibodyDrugConjugates"] = relationship(
        "AntibodyDrugConjugates",
        back_populates="model_organism_activity_data",
    )


# https://www.ebi.ac.uk/chembl/api/data/molecule/schema?format=json
# class ChemblMolecule(Base):
#     __tablename__ = "chembl_molecule"

#     molecule_chembl_id: Mapped[str] = mapped_column(
#         String(200), ForeignKey("compounds.molecule_chembl_id", ondelete="CASCADE")
#     )
#     dosed_ingredient: Mapped[bool] = mapped_column(Boolean)
#     first_approval: Mapped[int] = mapped_column(Integer)
#     first_in_class: Mapped[int] = mapped_column(Integer)
#     molecule_type: Mapped[str] = mapped_column(String(50))
#     natural_product: Mapped[int] = mapped_column(Integer)
#     oral: Mapped[bool] = mapped_column(Boolean)
#     orphan: Mapped[int] = mapped_column(Integer)
#     parenteral: Mapped[bool] = mapped_column(Boolean)
#     polymerflag: Mapped[int] = mapped_column(Integer)
#     prodrug: Mapped[int] = mapped_column(Integer)
#     therapeutic_flag: Mapped[bool] = mapped_column(Boolean)
#     topical: Mapped[bool] = mapped_column(Boolean)


# https://www.ebi.ac.uk/chembl/api/data/activity/schema?format=json
# class ChemblActivity(Base):
#     __tablename__ = "chembl_activity"

#     molecule_chembl_id: Mapped[str] = mapped_column(
#         String(200), ForeignKey("compounds.molecule_chembl_id", ondelete="CASCADE")
#     )
#     action_type: Mapped[str] = mapped_column(String(100))
#     activity_comment: Mapped[str] = mapped_column(Text())
#     activity_id: Mapped[int] = mapped_column(Integer)
#     # activity_properties Mapped[] = mapped_column() # Not sure what to do with this
#     assay_chembl_id: Mapped[str] = mapped_column(String(50))
#     assay_description: Mapped[str] = mapped_column(Text())
#     assay_type: Mapped[str] = mapped_column(String(10))
#     assay_variant_accession: Mapped[str] = mapped_column(String(50))
#     assay_variant_mutation: Mapped[str] = mapped_column(String(50))
#     bao_endpoint: Mapped[str] = mapped_column(String(50))
#     bao_format: Mapped[str] = mapped_column(String(50))
#     document_chembl_id: Mapped[str] = mapped_column(String(50))
#     document_journal: Mapped[str] = mapped_column(String(50))
#     document_year: Mapped[int] = mapped_column(Integer)
#     # ligand_efficiency: Mapped[] = mapped_column() # Not sure we need to include this yet
#     pchembl_value: Mapped[float] = mapped_column(Float)
#     qutd_units: Mapped[str] = mapped_column(String(50))
#     standard_flag: Mapped[int] = mapped_column(Integer)
#     standard_relation: Mapped[bool] = mapped_column(Boolean)
#     standard_text_value: Mapped[str] = mapped_column(Text())
#     standard_type: Mapped[str] = mapped_column(String(20))
#     standard_units: Mapped[str] = mapped_column(String(10))
#     standard_upper_value: Mapped[float] = mapped_column(Float)
#     standard_value: Mapped[float] = mapped_column(Float)
#     target_chembl_id: Mapped[str] = mapped_column(String(200))
#     target_organism: Mapped[str] = mapped_column(String(30))
#     target_pref_name: Mapped[str] = mapped_column(String(50))
#     target_tax_id: Mapped[int] = mapped_column(Integer)
#     toid: Mapped[int] = mapped_column(Integer)
#     type: Mapped[str] = mapped_column(String(50))
#     units: Mapped[str] = mapped_column(String(20))
#     uo_units: Mapped[str] = mapped_column(String(50))
#     upper_value: Mapped[float] = mapped_column(Float)
#     value: Mapped[float] = mapped_column(Float)


class CellLines(Base):
    __tablename__ = "cellosaurus_cell_lines"

    accession: Mapped[str] = mapped_column(String(32), primary_key=True)
    cell_line_name: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(100))
    date: Mapped[str] = mapped_column(Text())
    age_at_sampling: Mapped[str] = mapped_column(String(50))
    sex_of_cell: Mapped[str] = mapped_column(String(30))
    hierarchy: Mapped[str] = mapped_column(Text())

    # Comment fields
    cell_type: Mapped[str] = mapped_column(Text())
    derived_from_site: Mapped[str] = mapped_column(Text())
    donor_information: Mapped[str] = mapped_column(Text())
    doubling_time: Mapped[str] = mapped_column(Text())
    genome_ancestry: Mapped[str] = mapped_column(Text())
    hla_typing: Mapped[str] = mapped_column(Text())
    microsatellite_instability: Mapped[str] = mapped_column(Text())
    omics: Mapped[str] = mapped_column(Text())
    part_of: Mapped[str] = mapped_column(Text())
    population: Mapped[str] = mapped_column(Text())
    sequence_variation: Mapped[str] = mapped_column(Text())
    anecdotal: Mapped[str] = mapped_column(Text())
    biotechnology: Mapped[str] = mapped_column(Text())
    discontinued: Mapped[str] = mapped_column(Text())
    group_col: Mapped[str] = mapped_column(Text())
    misspelling: Mapped[str] = mapped_column(Text())
    registration: Mapped[str] = mapped_column(Text())
    virology: Mapped[str] = mapped_column(Text())
    caution: Mapped[str] = mapped_column(Text())
    characteristics: Mapped[str] = mapped_column(Text())
    karyotypic_information: Mapped[str] = mapped_column(Text())
    problematic_cell_line: Mapped[str] = mapped_column(Text())
    transformant: Mapped[str] = mapped_column(Text())
    miscellaneous: Mapped[str] = mapped_column(Text())
    from_col: Mapped[str] = mapped_column(Text())
    genetic_integration: Mapped[str] = mapped_column(Text())
    knockout_cell: Mapped[str] = mapped_column(Text())
    selected_for_resistance_to: Mapped[str] = mapped_column(Text())

    synonyms: Mapped[list["CellLineSynonyms"]] = relationship(
        back_populates="cell_line", cascade="all, delete-orphan"
    )

    diseases: Mapped[list["CellLineDisease"]] = relationship(
        back_populates="cell_line", cascade="all, delete-orphan"
    )


class CellLineSynonyms(Base):
    __tablename__ = "cell_line_synonyms"

    cellosaurus_accession: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("cellosaurus_cell_lines.accession", ondelete="CASCADE"),
        primary_key=True,
    )
    synonym: Mapped[str] = mapped_column(String(100), primary_key=True)
    source: Mapped[str] = mapped_column(String(50), primary_key=True)
    version: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    ### ORM layer (fields below don't show up in table but are used in queries later on for convenience)
    cell_line: Mapped["CellLines"] = relationship(back_populates="synonyms")


class CellLineDisease(Base):
    __tablename__ = "cell_line_disease"

    cellosaurus_accession: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("cellosaurus_cell_lines.accession", ondelete="CASCADE"),
        primary_key=True,
    )
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    source: Mapped[str] = mapped_column(String(4), primary_key=True)
    description: Mapped[str] = mapped_column(Text())

    ### ORM layer (fields below don't show up in table but are used in queries later on for convenience)
    cell_line: Mapped["CellLines"] = relationship(back_populates="diseases")


class OncoTree(Base):
    __tablename__ = "oncotree"

    # Tumor-type fields
    code: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(Text())
    main_type: Mapped[str] = mapped_column(String(200))
    color: Mapped[str] = mapped_column(String(64))
    level: Mapped[int] = mapped_column(Integer)
    parent_code: Mapped[str] = mapped_column(String(32), index=True)

    external_references: Mapped[str] = mapped_column(Text(), nullable=True)
    history: Mapped[str] = mapped_column(Text(), nullable=True)
    revocations: Mapped[str] = mapped_column(Text(), nullable=True)
    precursors: Mapped[str] = mapped_column(Text(), nullable=True)
    tissue: Mapped[str] = mapped_column(Text(), nullable=True)

    version_api_identifier: Mapped[str] = mapped_column(String(100), index=True)
    version_release_date: Mapped[str] = mapped_column(String(10))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class ATCCodes(Base):
    __tablename__ = "atc_codes"

    code: Mapped[str] = mapped_column(String(7), primary_key=True)
    description: Mapped[str] = mapped_column(Text())
