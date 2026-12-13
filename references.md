# Notes on the references

*A short mereological note* · revised 13 December 2026

The numbered entries retain the earlier reference-note order. They are independent of the numbering in each PDF. Each identifies the passage used and its bearing on the argument. Newly added sources appear first.

<a name="duntschli"></a>

## I. Düntsch and S. Li — contact and successful cuts

[On the Homogeneous Countable Boolean Contact Algebra](https://doi.org/10.12775/LLP.2013.012), *Logic and Logical Philosophy* 22(2) (2013), 213–251. [Institutional manuscript](https://brocku.ca/mathematics-science/computer-science/wp-content/uploads/sites/109/cs1301.pdf)

Lemma 3.2, printed page 8, states that the elements not in contact with their Boolean complements form a Boolean subalgebra, on which contact is material overlap. It attributes this result to Koppelberg, Düntsch and Winter, *Remarks on contact relations on Boolean algebras*, *Algebra Universalis* 68 (2012), 353–366. The preceding page describes finite contact relations through reflexive symmetric relations on atoms.

For unrestricted cuts, define contact by intersection of exact locations. For restricted qualitative access, two parts are in contact when one qualitative cell meets both locations. In each case the elements not contacting their material complements are precisely the successful cut occupants. This is the established algebraic background. The new restricted-cut theorem classifies compatible occupants and their exact atom counts, and the companion counts compatible signed records.

<a name="aigner"></a>

## 1. M. Aigner and E. Triesch

Their edge-search problem asks whether a named vertex is an endpoint of an unknown edge. In the two-atom case the vertices are candidate atom locations and an admissible pair of locations forms an edge. A simple gives the additional possibility that no edge is present. [Searching for an Edge in a Graph](https://doi.org/10.1002/jgt.3190120106)

<a name="angluin"></a>

## 2. D. Angluin and J. Chen

[Learning a Hidden Hypergraph](https://www.jmlr.org/papers/v7/angluin06a.html)

Section 1 defines an edge-detection query. Does the chosen set contain an entire edge? With atom locations as edges, the minimal regions returning yes are precisely those locations, since each atom has a private site. The paper allows queries on arbitrary sets. The containment test in the note asks whether any part fits inside the region left by deleting one site from the whole. With several cut blocks, a part in another block always fits. Exact occupancy asks whether some part fills the entire remaining region. [Article text, p. 2215](https://www.jmlr.org/papers/volume7/angluin06a/angluin06a.pdf#page=1)

There is an older description in voting theory. Call a region winning if it contains an entire atom. A site is a *veto player* if it belongs to every winning region, equivalently to every minimal winning region. Omitting it makes the remaining region lose. This describes the containment answers on a block. The inverse question adds the successful cuts and asks which atom locations the combined record forces. [Ishikawa and Nakamura (1979), §3, p. 228](https://orsj.org/wp-content/or-archives50/pdf/e_mag/Vol.22_03_225.pdf#page=4) · [Aziz (2008), Proposition 4.4](https://arxiv.org/pdf/0809.0519#page=5)

<a name="aristotle"></a>

## 3. Aristotle

In I.2 Aristotle considers an argument for indivisible magnitudes. Suppose that a body can be divided wherever one chooses. What would remain if it had been divided everywhere? At 317a he identifies the change in the supposition. The possibility of choosing any one place to divide does not establish that all the divisions can be made together. The finite note also asks when answers about several regions can hold together in a single inventory. [On Generation and Corruption, I.2, 316a–317a, trans. H. H. Joachim](https://classics.mit.edu/Aristotle/gener_corr.1.i.html)

<a name="bittner"></a>

## 4. T. Bittner and B. Smith

[A Theory of Granular Partitions](https://www.acsu.buffalo.edu/~bittner3/tgp.pdf)

Section 3.5 observes that two cells of a partition can have a mereological sum for which the partition has no cell. The overlap theorem in the note considers every cover within a given overlap allowance and asks when their answers determine the exact location of such a sum.

[Chapter text, §3.5](https://www.acsu.buffalo.edu/~bittner3/tgp.pdf#page=7)

<a name="calosi"></a>

## 5. C. Calosi

[To Make It Whole: Parts, Fusions, and Locations](https://doi.org/10.1017/S1755020325101020)

In §4.1, p. 32, Calosi attributes the principle formulated as (P.10), Arbitrary Partition, to Casati and Varzi. For each region an object pervades there must be a part of that object located exactly there. Applied separately to the two sides of any nontrivial cut of the whole in the note, the principle supplies an occupant on each side and makes the cut succeed. [Casati and Varzi, §7.2](#casativarzi)

<a name="cameron"></a>

## 6. P. J. Cameron and Vinod Kumar P. B.

[Graphs on Topological Spaces](https://arxiv.org/abs/2610.14783v1)

The preprint studies graphs and complexes associated with topological inseparability. Its existence and collaboration are confirmed in [Cameron’s account](https://cameroncounts.wordpress.com/2026/10/15/graphs-on-topological-spaces/) and [author bibliography](https://cameroncounts.github.io/web/publ/). The note proves its finite component and minimal-row reconstruction statements directly.

<a name="casativarzi"></a>

## 7. R. Casati and A. C. Varzi

In §7.2, p. 122, the authors observe that their first four axioms of location still leave room for a spatial part with no corresponding part of the thing located there. They add axiom (L.5) to require that correspondence. Applying it to both sides of a spatial partition supplies both occupants. The two questions on the sheet can then receive their answers in advance. [Parts and Places, ch. 7](https://doi.org/10.7551/mitpress/5253.003.0008)

<a name="caulfield"></a>

## 8. B. Caulfield and S. A. Seshia

The paper studies membership queries for Cartesian products of concept classes. For an inventory with known blocks, a global region is occupied precisely when each of its block traces is occupied. Adjoining whole blocks supplies known-positive coordinates for a local test. The conjecture asks for the exact worst-case cost of jointly probing these particular factors. [Modularity in Query-Based Concept Learning](https://proceedings.mlr.press/v288/caulfield25a.html)

<a name="chen"></a>

## 9. K. Chen, J. DeLeo and O. Henderschedt

[Graphs Generated from Minimal Sets of Finite Point-Set Topologies](https://arxiv.org/abs/2503.22490v1)

Theorem 5.1 characterizes graphs realized by intersections of minimal open neighbourhoods using an edge clique cover in which each covering clique contains a simplicial vertex. The introduction and §5 place these graphs in the earlier literature on upper bound graphs. The cited author version is dated 28 March 2025.

[Theorem 5.1](https://arxiv.org/html/2503.22490v1#S5)

<a name="dempster"></a>

## 10. A. P. Dempster

[Upper and Lower Probabilities Induced by a Multivalued Mapping](https://doi.org/10.1214/aoms/1177698950)

Equations (1.1) and (1.2) define the upper and lower inverse images of a set under a multivalued mapping. For a named atom, the first asks whether its location meets the region and the second whether it lies wholly inside. Taking the region to be all sites except one, the second question fails exactly when the atom occupies that omitted site. This is the incidence bit supplied by a coatom evaluation.

[Article text](https://www.stat.purdue.edu/~chuanhai/projects/DS/docs/67Annals.pdf)

<a name="desantis"></a>

## 11. D. DeSantis, E. Skau, D. P. Truong and B. Alexandrov

Appendix A.2 of the published paper (§6.2 in the preprint) identifies the nonzero minimal generators of a Boolean cone. These give the nonempty compulsory signatures in the simultaneous exact-location theorem. An observed empty signature also requires a covering atom here. [Published article](https://doi.org/10.1145/3522594) · [Preprint, Theorem 6](https://arxiv.org/pdf/2012.10496#page=20)

<a name="dowker"></a>

## 12. C. H. Dowker

[Homology Groups of Relations](https://doi.org/10.2307/1969768)

Dowker associates two simplicial complexes to a relation. On either side, a finite family spans a simplex when its members share a witness on the other side. The note applies it to the order relation.

<a name="evans"></a>

## 13. G. Evans

[Can There Be Vague Objects?](https://sites.ualberta.ca/~francisp/Phil428.526/EvansVagueObjects78.pdf)

The note reads the metaphysics of identity in the argument as Leibnizian. A difference genuinely attributable to one object and absent from the other suffices to tell them apart. In lines (2), (4) and (5), Evans attributes to one referent a property the other lacks and infers that they are distinct. His final paragraph appeals to further modal assumptions to reach definite inequality. Bîsceanu asks what happens when two readings of a single thing vary continuously. For their inequality to persist locally is for the readings to differ throughout some neighbourhood of the setting. That is the sense of the box in (Stab). Even a difference that persists leaves open whether distinct material parts occupy the two places.

[Journal record](https://doi.org/10.1093/analys/38.4.208)

<a name="maxcut"></a>

## 14. A. C. Giannopoulou, S. Kolay and S. Saurabh

[New Lower Bound on Max Cut of Hypergraphs with an Application to *r*-Set Splitting](https://doi.org/10.1007/978-3-642-29344-3_35)

Section 1 defines the cut size by counting hyperedges that meet both sides. For a fixed inventory, use the atoms as vertices and one hyperedge per site, counting sites with identical incidence separately. The maximum cut is then the overlap allowance needed to exhibit every proper part. The overlap theorem in the note takes the worst case over inventories with the same disjoint cuts.

[Article text, §1](https://cse.iitkgp.ac.in/~skolay/papers/setsplit.pdf#page=2)

<a name="gilmore"></a>

## 15. C. Gilmore and M. Leonard

[Composition and the Logic of Location: An Argument for Regionalism](https://academic.oup.com/mind/article-abstract/129/513/159/5237033)

Section 3 of the authors’ manuscript gives a countermodel in which materially disjoint objects have overlapping exact locations. The authors call the coincidence of spatial and material overlap the Overlap principle. The note identifies its exact consequence for the visibility of all parts in a fixed finite inventory. The union rule for fusions and the inverse question are specified separately in the note.

[Authors’ text](https://philarchive.org/archive/GILCAT-8)

<a name="grilletti"></a>

## 16. G. Grilletti and D. E. Quadrellaro

[Esakia Duals of Regular Heyting Algebras](https://doi.org/10.1007/s00012-023-00833-5)

Proposition 3.3 says that a regular proposition holds at a profile precisely when it holds at every maximal extension of that profile. Theorem 3.4, attributed there to Esakia, identifies the Boolean algebra of regular propositions by restriction to the maximal elements. In a finite poset a coatom omits one maximum. Its truth set therefore consists of the profiles outside that maximum’s downset. The note uses this specialization to identify the incidence information a cut record leaves open.

<a name="hearne"></a>

## 17. T. Hearne and C. Wagner

[Minimal Covers of Finite Sets](https://web.math.utk.edu/~cwagner/papers/minimal.pdf)

In §2, equation (1), Hearne and Wagner count minimal covers by assigning the points covered once to the members they distinguish, then assigning each remaining point to at least two members. The points covered once are the private sites in the note. For a connected cover, the negative containment answers identify the sites common to every member. A positive exact-occupancy answer after deleting a site says that this was the sole private site of a member. This second test applies separately in each cut block. [Counting argument, p. 248](https://web.math.utk.edu/~cwagner/papers/minimal.pdf#page=2)

[Journal record](https://www.sciencedirect.com/science/article/pii/0012365X73901416)

<a name="hockemeyer"></a>

## 18. C. Hockemeyer

[Using the Basis of a Knowledge Space for Determining the Fringe of a Knowledge State](https://doi.org/10.1006/jmps.1997.1170)

Theorem 1(i), p. 276, computes the *inner fringe* of a state from its basis. Applied to a whole block, deleting a site leaves an occupied region precisely when the basis members that avoid that site cover the rest of the block. Here the basis consists of the atom locations. The note asks the inverse question. Given the cut blocks and some of these deletion answers, when are the atom locations forced?

<a name="horgan"></a>

## 19. T. Horgan and M. Potrč

Horgan and Potrč propose that the cosmos is the only concrete particular. It varies from place to place and through time while lacking proper parts. Their account also allows ordinary claims about bodies to be true by indirect correspondence. The note takes up the question raised by the first proposal. If one bearer can vary across its extent, which facts could oblige us to count a second thing? [Blobjectivism and Indirect Correspondence, pp. 249–254](https://drive.google.com/file/d/122qQ2T0PYmIs5oL1wLHKZFNlGajO6s33/view)

<a name="jarvinen"></a>

## 20. J. Järvinen and S. Radeleczki

[Pseudo-Kleene Algebras Determined by Rough Sets](https://doi.org/10.1016/j.ijar.2023.108991)

Proposition 3.5 says that a region is exact for a reflexive relation precisely when it is a union of classes of the equivalence relation it generates. Relating two sites when they share an atom yields the successful sides of the note. The authors credit the tolerance case to Proposition 6.1.8 of Järvinen’s 1999 dissertation.

[Proposition 3.5](https://web.uni-miskolc.hu/~matradi/files/2023PseudoKleeme.pdf#page=11)

<a name="johnstonePointless"></a>

## 21. P. T. Johnstone

[The Point of Pointless Topology](https://doi.org/10.1090/S0273-0979-1983-15080-2)

Section 4, p. 47, explains why a closed localic diagonal gives a stronger axiom in the spatial case than the ordinary Hausdorff condition. The locale product can retain information absent from the ordinary product of point spaces.

[Article PDF](https://pages.jh.edu/rrynasi1/FoundationsOFMath/Literature/Frames%2BLocales/Johnstone1983ThePointOfPointlessTopology.pdf)

<a name="kant1756"></a>

## 22. I. Kant (1756)

In propositions V–VII Kant considers a simple substance that fills a divisible space. In his diagram the diameter of the circle measures how far the monad keeps other monads apart. A line through the circle can divide the space over which this force acts while leaving just one source of the force. Kant’s diagram offers a historical parallel to the question that grew out of the author’s reading of Evans. The note asks what exact locations allow us to infer about the parts on either side. [Physical Monadology, proposition V](https://korpora.org/kant/aa01/480.html) · [Proposition VII and diagram](https://korpora.org/kant/aa01/481.html)

<a name="kant1786"></a>

## 23. I. Kant (1786)

In Dynamics, proposition 4, Kant now argues that matter admits division without end into parts that are themselves matter. His proof appeals to repulsive force and to the mobility of the parts. In the second remark, p. 505, he identifies the premise that geometry alone would leave out. A reason is needed for saying that a material substance occupies each part of the space. The finite theorem asks what can be inferred when exact locations are specified at a given resolution. [Metaphysical Foundations of Natural Science, proposition 4](https://korpora.org/kant/aa04/503.html) · [Second remark](https://korpora.org/kant/aa04/505.html)

<a name="landPost"></a>

## 24. N. Land (@xenocosmography)

[Post on irreducible non-unity, 3 July 2025](https://x.com/xenocosmography/status/1940619118174261484)

Land asks, “Does ‘Three is the smallest unit of irreducible non-unity’ sound right to people?” On the reading developed in the opening, a compound whole has proper parts and is irreducible under disjoint cuts when every nontrivial cut fails. With distinct exact locations and fusion given by union, three is the least number of elementary sites on which a compound and a simple can agree on every such cut. His earlier essays develop the tripod analogy.

<a name="landTripod"></a>[Reign of the Tripod (2011)](https://oldnicksite.wordpress.com/2011/09/23/reign-of-the-tripod/) · <a name="landTriangles"></a>[Rough Triangles (2013)](https://legrandcontinent.eu/fr/wp-content/uploads/sites/2/2025/06/XENOSYSTEMS_FRAGMENTS-1.pdf#page=25)

<a name="leibniz"></a>

## 25. G. W. Leibniz

Section 13 explains how a single substance can have many affections and relations while remaining simple. Section 3 denies extension to the monad. The note begins where the spatial case adds a difficulty. What has to be true of one extended thing before a difference between two of its places amounts to a difference between two of its parts? [The Monadology, §§1–3, 13, trans. R. Latta](https://en.wikisource.org/wiki/Monadology/Latta_translation)

<a name="leonard"></a>

## 26. M. Leonard

[What Is Mereological Harmony?](https://doi.org/10.1007/s11229-015-0822-1)

Section 3.1 considers two extended simples whose locations partly coincide, with no common material part. Their two exclusive regions and their shared region give the incidence pattern of the three-site compound. Leonard uses it to distinguish spatial overlap from overlap in a region that is itself the exact location of an object.

[Author’s manuscript](https://www.academia.edu/11801479/What_is_Mereological_Harmony)

<a name="maclane"></a>

## 27. S. Mac Lane and I. Moerdijk

[Sheaves in Geometry and Logic: A First Introduction to Topos Theory](https://doi.org/10.1007/978-1-4612-0927-0)

Chapter II develops sheaves on a topological space. Chapter IV, Proposition 7.6 and Corollary 10.5, gives the coproduct description of disjoint joins and disjointness of coproduct injections. Together they identify a binary choice on an object with a decomposition into complementary summands. The original edition appeared in 1992.

[Book text](https://poisson.phc.dm.unipi.it/~ciuffreda/Libri/Sheaves_in_geometry_and_logic_a_first_introduction_to_topos_theory.pdf)

<a name="markosian"></a>

## 28. N. Markosian

Section 3 asks what makes one physical object a part of another. On Markosian’s Subregion Theory of Parthood, one is a part of the other just when its occupied region is included in the other’s. The finite note derives this ordering among the objects in each inventory. A further question remains even with that ordering in hand. Which of the regions on the sheet have occupants at all? [A Spatial Approach to Mereology](https://doi.org/10.1093/acprof:oso/9780199593828.003.0005) · [Author’s text, §3](https://philpapers.org/archive/marasa-5.pdf#page=5)

<a name="mcdaniel"></a>

## 29. K. McDaniel

McDaniel asks whether matter can have parts without end in a space made of points. In §IV he argues for that possibility and discusses regular open sets as a model of the parts of a gunky object. The refinement theorem begins with a prescribed finite record and constructs an atomless realization on a finer set of sites, keeping every exact-location answer on the old regions. [Gunky Objects in a Simple World, §§I and IV](https://www.krismcdaniel.com/wp-content/uploads/2019/01/GOSW.pdf)

<a name="mcmorris"></a>

## 30. F. R. McMorris and T. Zaslavsky

[Bound Graphs of a Partially Ordered Set](https://people.math.binghamton.edu/zaslav/Tpapers/bdg.pdf)

The definition of the upper bound graph assigns an edge to two distinct elements of a poset when they share an upper bound. This establishes priority for the underlying graph. The coauthor’s publication list, item 16, confirms the journal, year and pagination.

[Coauthor’s publication list](https://people.math.binghamton.edu/zaslav/Tpapers/index.html)

<a name="minian"></a>

## 31. E. G. Minian

[The Geometry of Relations](https://doi.org/10.1007/s11083-010-9146-4)

In the section on posets, finite spaces and nerves, Minian applies Dowker’s construction to the order relation. A face of his complex K is a finite family of elements with a common upper bound, exactly the complex used in the note.

[Author’s text, p. 4](https://arxiv.org/pdf/math/0702197#page=4)

<a name="mormann"></a>

## 32. T. Mormann

[Topological Aspects of Epistemology and Metaphysics](https://link.springer.com/chapter/10.1007/978-3-030-51821-9_7)

Mormann begins with two distinct points and asks what properties can distinguish them. With open sets as the admissible properties, a single distinguishing test gives the T₀ condition in Proposition 5.7. Requiring incompatible positive tests, one at each point, gives Hausdorff separation in Theorem 5.11. Bîsceanu reached the same separation condition independently by asking when the disagreement of two continuous readings must persist near every setting where they differ. The two routes meet at the classical closed-diagonal criterion. The proposition numbers above refer to the published chapter.

[Related author manuscript](https://philarchive.org/archive/THOTAL-6)

<a name="paasch"></a>

## 33. JT Paasch

[Topos Theory and Mereology](https://doi.org/10.3390/philosophies11040134)

Section 13, pp. 42–46, describes subobjects as generalized parts and orders them by factorization. Section 22, pp. 66–67, relates their meet to the classifier. Section 23, pp. 67–69, illustrates negation and double negation in a graph topos. Page 2 distinguishes the categorical treatment from a metaphysics of material objects.

<a name="psIamblichus"></a>

## 34. Pseudo-Iamblichus

[*The Theology of Arithmetic*, trans. Robin Waterfield (Phanes Press, 1988), p. 52](https://tradition.st/wp-content/uploads/2025/02/Iamblichus-The-Theology-of-Arithmetic.pdf#page=36)

In the excerpt headed “From Nicomachus’ Theology”, the triad is likened to an “unyielding” person. Waterfield uses “unyielding” for <span lang="grc">ἀτειρής</span>. The comparison turns on the impossibility of dividing three units into two equal groups. The adjective occurs on p. 18, line 10, of Vittorio de Falco’s Greek edition (Teubner, 1922). The opening argument concerns every disjoint cut, including an unequal division of the sites.

[Greek text, p. 18, lines 9–11](https://assets.acuity.institute/library/assets/5b5a4ae080b47deb9c8e1efcc67adda1ae247a424a5029ecceadfdba1c5f8031.pdf#page=37) · [Translator’s edition record](https://robinwaterfield.com/book/ps-iamblichus-the-theology-of-arithmetic/)

<a name="robertson"></a>

## 35. N. Robertson and P. D. Seymour

[Graph Minors. X. Obstructions to Tree-Decomposition](https://doi.org/10.1016/0095-8956(91)90061-N)

Section 3, p. 159, defines the connectivity of an edge subset in a fixed hypergraph by counting the vertices incident with edges on both sides. For a material part these are the sites it shares with its material complement. The proposition on separation at a given part fixes the cut record and a region admitting an occupant, and finds the least value across compatible inventories that realize the specified region as an exact location.

[Article text, p. 159](https://web.math.princeton.edu/~pds/papers/GM10/paper.pdf#page=7)

<a name="spendlove"></a>

## 36. K. Spendlove and R. Vandervorst

[The Algebra of Semi-flows: A Tale of Two Topologies](https://arxiv.org/abs/2207.06971v2)

Proposition 2.26 identifies the atoms of the regular-closed algebra with the closures of the maximal points. In a finite profile space each such closure is a facet. Ordinary set complement exchanges these regular-closed atoms with the coatoms of the regular-open algebra, giving the reverse formula in the theorem on the logical invariant.

[Proposition 3.7 in the 2022 version](https://arxiv.org/pdf/2207.06971v1#page=16) · [Proposition 2.26 in the 2025 revision](https://arxiv.org/pdf/2207.06971v2#page=30)

<a name="stacksHausdorff"></a>

## 37. The Stacks Project Authors

[The Stacks Project · Tag 08ZE](https://stacks.math.columbia.edu/tag/08ZE)

Topology, Lemma 5.3.1, Tag 08ZE. A space is Hausdorff if and only if its diagonal is closed in the ordinary product space. Taking inverse images gives the disagreement test for two continuous readings.

<a name="steen"></a>

## 38. L. A. Steen and J. A. Seebach, Jr.

[Counterexamples in Topology](https://doi.org/10.1007/978-1-4612-6290-9)

The section “Separation Axioms” gives the tests used in the appendix. At T₂½ the authors require neighbourhoods with disjoint closures and call the property *completely Hausdorff*. The appendix uses *Urysohn* for this same disjoint-closure condition. Even these two closed neighbourhoods can leave points outside both.

[Book text](https://web.math.ucsb.edu/~bigelow/books/counterexamples.pdf)

<a name="trevisan"></a>

## 39. L. Trevisan

Theorems 6 and 7 give counting completeness for circuits and for 3-CNF satisfactions with a reduction preserving the number of solutions. The mixed-record construction here gives a separate bijection from satisfying assignments to inventories of a fixed rank. [Notes for Lecture 6](https://theory.stanford.edu/~trevisan/cs254-14/lecture06.pdf#page=2)

<a name="vanInwagen"></a>

## 40. P. van Inwagen

Van Inwagen opens with the northern half of the Eiffel Tower. A line can pick out that half of the tower’s space. Does a material object already occupy just that region while the tower stands intact? The doctrine he argues against says that there is such an occupant at every *occupiable* subregion of a body’s location at the given time. The note treats the presence of that occupant as a question one may ask. [The Doctrine of Arbitrary Undetached Parts, p. 123](https://doi.org/10.1111/j.1468-0114.1981.tb00051.x)

<a name="varzi1996"></a>

## 41. A. C. Varzi

[Parts, Wholes, and Part-Whole Relations: The Prospects of Mereotopology](https://www.columbia.edu/~av72/papers/Dke_1996.pdf)

Equation (48) defines a whole as self-connected when any two nonzero summands whose fusion is the whole are in contact. Interpreting contact as intersection of exact locations gives the criterion for a whole to form one cut block.

<a name="varzi"></a>

## 42. A. C. Varzi

[Spatial Reasoning and Ontology: Parts, Wholes, and Locations](https://www.columbia.edu/~av72/papers/Space_2007.pdf)

Section 3.3.2 describes top mirroring, the assumption that appropriate subregions of the location must themselves be the locations of parts. Figure 1.25 illustrates the issue with an extended atom. The inverse problem in the note asks which occupied regions are forced when all the cut outcomes are given.

<a name="wiseman"></a>

## 43. G. Wiseman

[Number of Connected Minimal Covers of n Vertices](https://oeis.org/A293510)

Wiseman lists all four connected minimal covers on three labelled sites and gives the total of 23 on four. His three-site list already contains the simple and each of the three compounds in the companion’s opening example. Any two of the three one-site deletions distinguish these four covers. On three sites the surviving pair contains a part precisely when it is exactly occupied. On four sites the surviving region is a triple and these two tests can give different answers. Even all four deletion answers can leave the shared site undetermined. The note's parity argument recovers every four-site inventory from the pair and deletion answers together. The theorem on recovery on five sites classifies the five-site records with all cuts withheld. The accompanying enumeration checks its proof on all 462 labelled inventories.

<a name="pietruszczak"></a>

## 44. A. Pietruszczak

Theorem 2.3 identifies Tarski’s mereological structures, with a fusion for every nonempty family, with the nonzero elements of nontrivial complete Boolean algebras. The companion retains the zero element and asks which algebras can realize prescribed locations and cuts. [Classical Mereology Is Not Elementarily Axiomatizable, pp. 490–491](https://doi.org/10.12775/LLP.2015.017)

<a name="kozen"></a>

## 45. D. Kozen

Kozen gives a decision procedure and complexity bounds for the first-order theory of Boolean algebras. The companion reduces a question about every refinement of a finite record to validity in that theory. [Complexity of Boolean Algebras](https://research.ibm.com/publications/complexity-of-boolean-algebras)

<a name="dunham"></a>

## 46. W. Dunham

Dunham characterizes Levine’s T½ spaces by the condition used in the appendix. Each singleton is either open or closed. In the two-point Sierpiński space, one point is open and the other is closed. Neither singleton is clopen, so the two cannot be assigned different locally supported labels. [T½-Spaces, *Kyungpook Mathematical Journal* 17 (1977), 161–169, zbMATH Open record](https://zbmath.org/3594257)

<a name="kemoto"></a>

## 47. N. Kemoto

Kemoto’s account of the higher separation axioms is a reference for the numbered conditions in the appendix. The material question there fixes a region and asks how many atoms its exact occupant and its complement can have. Its answer counts the clopen pieces available on each side. [Higher Separation Axioms, pp. 158–161](https://doi.org/10.1016/B978-044450355-8/50043-X)

<a name="levine"></a>

## 48. N. Levine

Levine calls a set generalized closed when every open set that contains it also contains its closure. He introduces T½ for spaces in which every generalized closed set is closed. Dunham gives the equivalent test on singletons. [Generalized Closed Sets in Topology, *Rendiconti del Circolo Matematico di Palermo* 19 (1970), 89–96](https://link.springer.com/article/10.1007/BF02843888)

<a name="mahoozi"></a>

## 49. N. Mahoozi

In §8.2, Proposition 8.5, the closure of a pole contains every point for which it is one of the nearest poles. The interior of that closure contains precisely the points for which it is the sole nearest pole. A case shared with a rival pole lies on the boundary. Proposition 8.12 identifies the regular-open algebra of the polar topology with the powerset of the poles. Mahoozi uses this structure to understand borderline classification. The material question in the note asks whether a region picked out by such tests has an exact occupant. [Philosophy of Vagueness: A Topological Perspective, pp. 177–182](https://hdl.handle.net/2445/192360)

<a name="stacksComponents"></a>

## 50. The Stacks Project Authors

For any positive finite number *k*, a space with at least *k* connected components admits a partition into *k* nonempty clopens. One can split a disconnected piece until there are enough pieces. Remark 5.7.4 also shows why the connected component of a specified point can be smaller than the intersection of its clopen neighbourhoods. The appendix uses the finite partition fact on the two sides of a prescribed region to count private pieces for the atoms and a shared piece for their overlap. [Topology, §5.7, “Connected components”](https://stacks.math.columbia.edu/tag/004R) · [Proof of Lemma 5.7.7](https://stacks.math.columbia.edu/tag/07VB)

In a related worked example, Järvinen and Radeleczki calculate the lower approximation of {a,b} in the fixed path a–b–c as {a}, which singles out b as the site in the pair related to c.

[Järvinen and Radeleczki, Example 4 and Table 2](https://web.uni-miskolc.hu/~matradi/files/2019%20CoveringsTolerancesAlgebras.pdf#page=6)


<a name="lewisEvans"></a>

## 51. D. Lewis

On pp. 129–130 Lewis asks when the indeterminacy of an identity sentence can be attributed to an object. If a name has indeterminate reference, a change in its interpretation can explain the change of truth value. Lewis also prints Evans’s reply endorsing his reading. [Vague Identity: Evans Misunderstood](https://doi.org/10.1093/analys/48.3.128)

<a name="stone"></a>

## 52. M. H. Stone

The points of the Stone space of a Boolean algebra are its ultrafilters. Each nonzero element determines a nonempty clopen set of points. A set of points is dense exactly when it meets each such clopen. The companion uses this cardinal when a fine site must respect binary fusion. [The Theory of Representations for Boolean Algebras](https://doi.org/10.1090/S0002-9947-1936-1501865-8)
