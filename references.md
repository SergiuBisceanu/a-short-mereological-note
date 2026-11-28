# Notes on the references

*A short mereological note* · 28 November 2026

The entries follow the bibliography’s numbering. Each identifies the passage used and its bearing on the argument.

<a name="angluin"></a>

## 1. D. Angluin and J. Chen

[Learning a Hidden Hypergraph](https://www.jmlr.org/papers/v7/angluin06a.html)

Section 1 defines an edge-detection query. Does the chosen set contain an entire edge? With atom locations as edges, the minimal regions returning yes are precisely those locations, since each atom has a private site. The paper allows queries on arbitrary sets. The containment test in the note asks whether any part fits inside the region left by deleting one site from the whole. With several cut blocks, a part in another block always fits. Exact occupancy asks whether some part fills the entire remaining region. [Article text, p. 2215](https://www.jmlr.org/papers/volume7/angluin06a/angluin06a.pdf#page=1)

There is an older description in voting theory. Call a region winning if it contains an entire atom. A site is a *veto player* if it belongs to every winning region, equivalently to every minimal winning region. Omitting it makes the remaining region lose. This describes the containment answers on a block. The inverse question adds the successful cuts and asks which atom locations the combined record forces. [Ishikawa and Nakamura (1979), §3, p. 228](https://orsj.org/wp-content/or-archives50/pdf/e_mag/Vol.22_03_225.pdf#page=4) · [Aziz (2008), Proposition 4.4](https://arxiv.org/pdf/0809.0519#page=5)

<a name="bittner"></a>

## 2. T. Bittner and B. Smith

[A Theory of Granular Partitions](https://www.acsu.buffalo.edu/~bittner3/tgp.pdf)

Section 3.5 observes that two cells of a partition can have a mereological sum for which the partition has no cell. Theorem 6 considers every cover within a given overlap allowance and asks when their answers determine the exact location of such a sum.

[Chapter text, §3.5](https://www.acsu.buffalo.edu/~bittner3/tgp.pdf#page=7)

<a name="calosi"></a>

## 3. C. Calosi

[To Make It Whole: Parts, Fusions, and Locations](https://doi.org/10.1017/S1755020325101020)

Section 4.1 credits Arbitrary Partition to Casati and Varzi. Formula (P.10) requires a part of an object to occupy exactly every subregion the object pervades. Applied to the whole, this would make every eligible cut in the note succeed.

<a name="cameron"></a>

## 4. P. J. Cameron and Vinod Kumar P. B.

[Graphs on Topological Spaces](https://arxiv.org/abs/2610.14783v1)

Definition 9.1 identifies the inseparability complex with the nerve of all least open neighbourhoods. Proposition 6.5 identifies its graph components with the components of the space. The proof of Theorem 7.3, equation (5), describes the closed graph neighbourhoods from which its facets can be recovered.

[Theorem 7.3](https://arxiv.org/html/2610.14783v1#S7) · [Definition 9.1](https://arxiv.org/html/2610.14783v1#S9)

<a name="chen"></a>

## 5. K. Chen, J. DeLeo and O. Henderschedt

[Graphs Generated from Minimal Sets of Finite Point-Set Topologies](https://arxiv.org/abs/2503.22490v1)

Theorem 5.1 characterizes graphs realized by intersections of minimal open neighbourhoods using an edge clique cover in which each covering clique contains a simplicial vertex. The introduction and §5 place these graphs in the earlier literature on upper bound graphs. The cited author version is dated 28 March 2025.

[Theorem 5.1](https://arxiv.org/html/2503.22490v1#S5)

<a name="dempster"></a>

## 6. A. P. Dempster

[Upper and Lower Probabilities Induced by a Multivalued Mapping](https://doi.org/10.1214/aoms/1177698950)

Equations (1.1) and (1.2) define the upper and lower inverse images of a set under a multivalued mapping. For a named atom, the first asks whether its location meets the region and the second whether it lies wholly inside. Taking the region to be all sites except one, the second question fails exactly when the atom occupies that omitted site. This is the incidence bit supplied by a coatom evaluation.

[Article text](https://www.stat.purdue.edu/~chuanhai/projects/DS/docs/67Annals.pdf)

<a name="dowker"></a>

## 7. C. H. Dowker

[Homology Groups of Relations](https://doi.org/10.2307/1969768)

Dowker associates two simplicial complexes to a relation. On either side, a finite family spans a simplex when its members share a witness on the other side. The note applies it to the order relation.

<a name="evans"></a>

## 8. G. Evans

[Can There Be Vague Objects?](https://sites.ualberta.ca/~francisp/Phil428.526/EvansVagueObjects78.pdf)

Page 208 is the entire article. In lines (2), (4) and (5), a difference in properties yields nonidentity by Leibniz’s Law. Evans makes the final move to definite inequality under additional modal assumptions. The note interprets its own box in (Stab) as persistence through a neighbourhood. The step from distinguishable places to material parts needs a separate premise.

[Journal record](https://doi.org/10.1093/analys/38.4.208)

<a name="maxcut"></a>

## 9. A. C. Giannopoulou, S. Kolay and S. Saurabh

[New Lower Bound on Max Cut of Hypergraphs with an Application to *r*-Set Splitting](https://doi.org/10.1007/978-3-642-29344-3_35)

Section 1 defines the cut size by counting hyperedges that meet both sides. For a fixed inventory, use the atoms as vertices and one hyperedge per site, counting sites with identical incidence separately. The maximum cut is then the overlap allowance needed to exhibit every proper part. Theorem 6 takes the worst case over inventories with the same disjoint cuts.

[Article text, §1](https://cse.iitkgp.ac.in/~skolay/papers/setsplit.pdf#page=2)

<a name="gilmore"></a>

## 10. C. Gilmore and M. Leonard

[Composition and the Logic of Location: An Argument for Regionalism](https://academic.oup.com/mind/article-abstract/129/513/159/5237033)

Section 3 of the authors’ manuscript gives a countermodel in which materially disjoint objects have overlapping exact locations. The authors call the coincidence of spatial and material overlap the Overlap principle. The note identifies its exact consequence for the visibility of all parts in a fixed finite inventory. The union rule for fusions and the inverse question are specified separately in the note.

[Authors’ text](https://philarchive.org/archive/GILCAT-8)

<a name="grilletti"></a>

## 11. G. Grilletti and D. E. Quadrellaro

[Esakia Duals of Regular Heyting Algebras](https://doi.org/10.1007/s00012-023-00833-5)

Proposition 3.3 says that a regular proposition holds at a profile precisely when it holds at every maximal extension of that profile. Theorem 3.4, attributed there to Esakia, identifies the Boolean algebra of regular propositions by restriction to the maximal elements. In a finite poset a coatom omits one maximum. Its truth set therefore consists of the profiles outside that maximum’s downset. The note uses this specialization to identify the incidence information a cut record leaves open.

<a name="hearne"></a>

## 12. T. Hearne and C. Wagner

[Minimal Covers of Finite Sets](https://web.math.utk.edu/~cwagner/papers/minimal.pdf)

In §2, equation (1), Hearne and Wagner count minimal covers by assigning the points covered once to the members they distinguish, then assigning each remaining point to at least two members. The points covered once are the private sites in the note. For a connected cover, the negative containment answers identify the sites common to every member. A positive exact-occupancy answer after deleting a site says that this was the sole private site of a member. This second test applies separately in each cut block. [Counting argument, p. 248](https://web.math.utk.edu/~cwagner/papers/minimal.pdf#page=2)

[Journal record](https://www.sciencedirect.com/science/article/pii/0012365X73901416)

<a name="hockemeyer"></a>

## 13. C. Hockemeyer

[Using the Basis of a Knowledge Space for Determining the Fringe of a Knowledge State](https://doi.org/10.1006/jmps.1997.1170)

Theorem 1(i), p. 276, computes the *inner fringe* of a state from its basis. Applied to a whole block, deleting a site leaves an occupied region precisely when the basis members that avoid that site cover the rest of the block. Here the basis consists of the atom locations. The note asks the inverse question. Given the cut blocks and some of these deletion answers, when are the atom locations forced?

<a name="jarvinen"></a>

## 14. J. Järvinen and S. Radeleczki

[Pseudo-Kleene Algebras Determined by Rough Sets](https://doi.org/10.1016/j.ijar.2023.108991)

Proposition 3.5 says that a region is exact for a reflexive relation precisely when it is a union of classes of the equivalence relation it generates. Relating two sites when they share an atom yields the successful sides of the note. The authors credit the tolerance case to Proposition 6.1.8 of Järvinen’s 1999 dissertation.

[Proposition 3.5](https://web.uni-miskolc.hu/~matradi/files/2023PseudoKleeme.pdf#page=11)

<a name="johnstonePointless"></a>

## 15. P. T. Johnstone

[The Point of Pointless Topology](https://doi.org/10.1090/S0273-0979-1983-15080-2)

Section 4, p. 47, explains why a closed localic diagonal gives a stronger axiom in the spatial case than the ordinary Hausdorff condition. The locale product can retain information absent from the ordinary product of point spaces.

[Article PDF](https://pages.jh.edu/rrynasi1/FoundationsOFMath/Literature/Frames%2BLocales/Johnstone1983ThePointOfPointlessTopology.pdf)

<a name="landPost"></a>

## 16. N. Land (@xenocosmography)

[Post on irreducible non-unity, 3 July 2025](https://x.com/xenocosmography/status/1940619118174261484)

Land asks, “Does ‘Three is the smallest unit of irreducible non-unity’ sound right to people?” On the reading developed in the opening, a compound whole has proper parts and is irreducible under disjoint cuts when every nontrivial cut fails. With distinct exact locations and fusion given by union, three is the least number of elementary sites on which a compound and a simple can agree on every such cut. His earlier essays develop the tripod analogy.

<a name="landTripod"></a>[Reign of the Tripod (2011)](https://oldnicksite.wordpress.com/2011/09/23/reign-of-the-tripod/) · <a name="landTriangles"></a>[Rough Triangles (2013)](https://legrandcontinent.eu/fr/wp-content/uploads/sites/2/2025/06/XENOSYSTEMS_FRAGMENTS-1.pdf#page=25)

<a name="leonard"></a>

## 17. M. Leonard

[What Is Mereological Harmony?](https://doi.org/10.1007/s11229-015-0822-1)

Section 3.1 considers two extended simples whose locations partly coincide, with no common material part. Their two exclusive regions and their shared region give the incidence pattern of the three-site compound. Leonard uses it to distinguish spatial overlap from overlap in a region that is itself the exact location of an object.

[Author’s manuscript](https://www.academia.edu/11801479/What_is_Mereological_Harmony)

<a name="maclane"></a>

## 18. S. Mac Lane and I. Moerdijk

[Sheaves in Geometry and Logic: A First Introduction to Topos Theory](https://doi.org/10.1007/978-1-4612-0927-0)

Chapter II develops sheaves on a topological space. Chapter IV, Proposition 7.6 and Corollary 10.5, gives the coproduct description of disjoint joins and disjointness of coproduct injections. Together they identify a binary choice on an object with a decomposition into complementary summands. The original edition appeared in 1992.

[Book text](https://poisson.phc.dm.unipi.it/~ciuffreda/Libri/Sheaves_in_geometry_and_logic_a_first_introduction_to_topos_theory.pdf)

<a name="mcmorris"></a>

## 19. F. R. McMorris and T. Zaslavsky

[Bound Graphs of a Partially Ordered Set](https://people.math.binghamton.edu/zaslav/Tpapers/bdg.pdf)

The definition of the upper bound graph assigns an edge to two distinct elements of a poset when they share an upper bound. This establishes priority for the underlying graph. The coauthor’s publication list, item 16, confirms the journal, year and pagination.

[Coauthor’s publication list](https://people.math.binghamton.edu/zaslav/Tpapers/index.html)

<a name="minian"></a>

## 20. E. G. Minian

[The Geometry of Relations](https://doi.org/10.1007/s11083-010-9146-4)

In the section on posets, finite spaces and nerves, Minian applies Dowker’s construction to the order relation. A face of his complex K is a finite family of elements with a common upper bound, exactly the complex used in the note.

[Author’s text, p. 4](https://arxiv.org/pdf/math/0702197#page=4)

<a name="mormann"></a>

## 21. T. Mormann

[Topological Aspects of Epistemology and Metaphysics](https://link.springer.com/chapter/10.1007/978-3-030-51821-9_7)

Section 5, Proposition 5.7 and Theorem 5.11 of the published chapter, identifies the respective topological formulations of the identity of indiscernibles with T₀ and Hausdorff separation. The separately circulated manuscript uses different numbering. The note distinguishes this converse Leibnizian question from the use of indiscernibility of identicals in Evans.

[Related author manuscript](https://philarchive.org/archive/THOTAL-6)

<a name="paasch"></a>

## 22. JT Paasch

[Topos Theory and Mereology](https://doi.org/10.3390/philosophies11040134)

Section 13, pp. 42–46, describes subobjects as generalized parts and orders them by factorization. Section 22, pp. 66–67, relates their meet to the classifier. Section 23, pp. 67–69, illustrates negation and double negation in a graph topos. Page 2 distinguishes the categorical treatment from a metaphysics of material objects.

<a name="psIamblichus"></a>

## 23. Pseudo-Iamblichus

[*The Theology of Arithmetic*, trans. Robin Waterfield (Phanes Press, 1988), p. 52](https://tradition.st/wp-content/uploads/2025/02/Iamblichus-The-Theology-of-Arithmetic.pdf#page=36)

In the excerpt headed “From Nicomachus’ Theology”, the triad is likened to an “unyielding” person. Waterfield uses “unyielding” for <span lang="grc">ἀτειρής</span>. The comparison turns on the impossibility of dividing three units into two equal groups. The adjective occurs on p. 18, line 10, of Vittorio de Falco’s Greek edition (Teubner, 1922). The opening argument concerns every disjoint cut, including an unequal division of the sites.

[Greek text, p. 18, lines 9–11](https://assets.acuity.institute/library/assets/5b5a4ae080b47deb9c8e1efcc67adda1ae247a424a5029ecceadfdba1c5f8031.pdf#page=37) · [Translator’s edition record](https://robinwaterfield.com/book/ps-iamblichus-the-theology-of-arithmetic/)

<a name="robertson"></a>

## 24. N. Robertson and P. D. Seymour

[Graph Minors. X. Obstructions to Tree-Decomposition](https://doi.org/10.1016/0095-8956(91)90061-N)

Section 3, p. 159, defines the connectivity of an edge subset in a fixed hypergraph by counting the vertices incident with edges on both sides. For a material part these are the sites it shares with its material complement. Proposition 5 fixes the cut record and a region admitting an occupant, and finds the least value across compatible inventories that realize the specified region as an exact location.

[Article text, p. 159](https://web.math.princeton.edu/~pds/papers/GM10/paper.pdf#page=7)

<a name="spendlove"></a>

## 25. K. Spendlove and R. Vandervorst

[The Algebra of Semi-flows: A Tale of Two Topologies](https://arxiv.org/abs/2207.06971v2)

Proposition 2.26 identifies the atoms of the regular-closed algebra with the closures of the maximal points. In a finite profile space each such closure is a facet. Ordinary set complement exchanges these regular-closed atoms with the coatoms of the regular-open algebra, giving the reverse formula of Theorem 3.

[Proposition 3.7 in the 2022 version](https://arxiv.org/pdf/2207.06971v1#page=16) · [Proposition 2.26 in the 2025 revision](https://arxiv.org/pdf/2207.06971v2#page=30)

<a name="stacksHausdorff"></a>

## 26. The Stacks Project Authors

[The Stacks Project · Tag 08ZE](https://stacks.math.columbia.edu/tag/08ZE)

Topology, Lemma 5.3.1, Tag 08ZE. A space is Hausdorff if and only if its diagonal is closed in the ordinary product space. Taking inverse images gives the disagreement test for two continuous readings.

<a name="steen"></a>

## 27. L. A. Steen and J. A. Seebach, Jr.

[Counterexamples in Topology](https://doi.org/10.1007/978-1-4612-6290-9)

The section “Separation Axioms” in the second edition gives the definitions behind the table. The numbered conventions for the stronger axioms are those stated in the note.

[Book text](https://web.math.ucsb.edu/~bigelow/books/counterexamples.pdf)

<a name="varzi1996"></a>

## 28. A. C. Varzi

[Parts, Wholes, and Part-Whole Relations: The Prospects of Mereotopology](https://www.columbia.edu/~av72/papers/Dke_1996.pdf)

Equation (48) defines a whole as self-connected when any two nonzero summands whose fusion is the whole are in contact. Interpreting contact as intersection of exact locations gives the criterion for a whole to form one cut block.

<a name="varzi"></a>

## 29. A. C. Varzi

[Spatial Reasoning and Ontology: Parts, Wholes, and Locations](https://www.columbia.edu/~av72/papers/Space_2007.pdf)

Section 3.3.2 describes top mirroring, the assumption that appropriate subregions of the location must themselves be the locations of parts. Figure 1.25 illustrates the issue with an extended atom. The inverse problem in the note asks which occupied regions are forced when all the cut outcomes are given.

<a name="wiseman"></a>

## 30. G. Wiseman

[Number of Connected Minimal Covers of n Vertices](https://oeis.org/A293510)

Wiseman lists all four connected minimal covers on three labelled sites and gives the total of 23 on four. His three-site list already contains the simple and each of the three compounds in the opening table. Any two of the three one-site deletions distinguish these four covers. On three sites the surviving pair contains a part precisely when it is exactly occupied. On four sites the surviving region is a triple and these two tests can give different answers. Even all four deletion answers can leave the shared site undetermined. The note's parity argument recovers every four-site inventory from the pair and deletion answers together. Theorem 2 classifies the five-site records with all cuts withheld. The accompanying enumeration checks its proof on all 462 labelled inventories.

In a related worked example, Järvinen and Radeleczki calculate the lower approximation of {a,b} in the fixed path a–b–c as {a}, which singles out b as the site in the pair related to c.

[Järvinen and Radeleczki, Example 4 and Table 2](https://web.uni-miskolc.hu/~matradi/files/2019%20CoveringsTolerancesAlgebras.pdf#page=6)
