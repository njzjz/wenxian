"""Tests for generating outputs from references."""

from __future__ import annotations

import pytest

from wenxian.feeder.pubmed import Pubmed
from wenxian.reference import Reference

from .cases import TEST_CASES, ReferenceCase


def _create_test_param(test_case: ReferenceCase, expected_value: str):
    """Create a pytest.param with skip marks if needed."""
    return pytest.param(
        test_case.reference,
        expected_value,
        marks=pytest.mark.skip(reason=test_case.skip_reason)
        if test_case.skip_reason
        else (),
    )


@pytest.mark.parametrize(
    "reference, expected",
    [_create_test_param(cc, cc.expected_bibtex) for cc in TEST_CASES],
)
def test_bibtex(reference: Reference, expected):
    """Test generating BibTeX entries from references."""
    assert reference.bibtex.strip() == expected


@pytest.mark.parametrize(
    "reference, expected",
    [_create_test_param(cc, cc.expected_markdown) for cc in TEST_CASES],
)
def test_markdown(reference: Reference, expected):
    """Test generating Markdown from references."""
    assert reference.markdown.strip() == expected


@pytest.mark.parametrize(
    "reference, expected",
    [_create_test_param(cc, cc.expected_text) for cc in TEST_CASES],
)
def test_text(reference: Reference, expected):
    """Test generating text from references."""
    assert reference.text.strip() == expected


@pytest.mark.parametrize(
    "journal, expected",
    [
        ("Cogn. Comput.", "Cogn. Comput."),
        ("Cognitive Computation", "Cogn. Comput."),
        ("Cogn Comput", "Cogn Comput."),
        ("npj Artif. Intell.", "npj Artif. Intell."),
        ("npj Artificial Intelligence", "npj Artif. Intell."),
        ("npj Comput. Mater.", "npj Comput. Mater."),
        ("npj Computational Materials", "npj Comput. Mater."),
        ("Journal of Physics: Condensed Matter", "J. Phys.: Condens. Matter"),
        ("J. Phys.: Condens. Matter", "J. Phys.: Condens. Matter"),
        ("Journal of Cheminformatics", "J. Cheminform."),
        ("The journal of physical chemistry. A", "J. Phys. Chem. A"),
        ("Artificial Intelligence Review", "Artif. Intell. Rev."),
        ("J. Chem. Theory Comput.", "J. Chem. Theory Comput."),
    ],
)
def test_journal_abbr(journal: str, expected: str):
    """Test journal abbreviation edge cases."""
    assert Reference(journal=journal).journal_abbr == expected


def test_pubmed_iop_journal_subtitle():
    """Test stripping PubMed's IOP subtitle before abbreviating."""
    xml = b"""
    <PubmedArticleSet>
      <PubmedArticle>
        <MedlineCitation>
          <Article>
            <Journal>
              <Title>Journal of physics. Condensed matter : an Institute of Physics journal</Title>
              <JournalIssue>
                <Volume>29</Volume>
                <Issue>27</Issue>
                <PubDate><Year>2017</Year></PubDate>
              </JournalIssue>
            </Journal>
            <ArticleTitle>Example title.</ArticleTitle>
            <Pagination><MedlinePgn>273002</MedlinePgn></Pagination>
            <AuthorList>
              <Author><LastName>Doe</LastName><ForeName>Jane</ForeName></Author>
            </AuthorList>
          </Article>
        </MedlineCitation>
        <PubmedData>
          <ArticleIdList>
            <ArticleId IdType="doi">10.1088/1361-648X/aa680e</ArticleId>
          </ArticleIdList>
        </PubmedData>
      </PubmedArticle>
    </PubmedArticleSet>
    """
    ref = Pubmed()._from_content(xml, validate_doi="10.1088/1361-648X/aa680e")
    assert ref is not None
    assert ref.journal == "Journal of Physics: Condensed Matter"
    assert ref.journal_abbr == "J. Phys.: Condens. Matter"
