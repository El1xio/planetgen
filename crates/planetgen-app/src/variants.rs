//! What sets each catalogue variant apart from its base kind, in a sentence or two.
//! Stars and the brown dwarf are described with the base kinds (info.rs).

pub fn variant_text(prefix: &str) -> Option<&'static str> {
    Some(match prefix {
        // Mondes artificiels
        "ECC" => "Le siège d'un pouvoir galactique : d'immenses districts en anneaux concentriques autour de mégastructures étagées, de marbre et d'or, qui brillent toute la nuit.",
        "ECR" => "Une ruche d'acier sombre et de bronze, dense à perte de vue, où les tours s'allument en blanc froid.",
        "ECI" => "Un monde-usine bâti comme un chantier naval : plaques d'acier rouillé, proues ocre penchées sur le vide, grues et hauts fourneaux sous une poussière rousse.",
        "ECN" => "Des logements empilés entre des pylônes sombres, des enseignes en japonais, des places mouillées où se reflètent les néons : un monde qui vit la nuit.",
        "ECV" => "Une ville basse et régulière, toute dans la même teinte de verre et d'acier, d'où montent de rares forêts de gratte-ciel : façades miroir, enseignes pâles, et une brume bleue où se perdent les lumières.",
        "ECF" => "Des colosses aux coques claires, ouverts comme des fleurs, au-dessus d'une ville basse couverte de jardins et de terrains de jeu ; entre les toits, des gorges de lumière où filent les vaisseaux.",
        "ECA" => "Un monde de tôles grises : de hautes tours aveugles, plaquées d'acier du pied à la cime, où brillent quelques fenêtres ; à leurs pieds, des ponts usinés à perte de vue sous une brume froide que percent des projecteurs.",
        "ACM" => "La cité d'acier des monolithes : chaque tour est un seul bloc aux coins abattus, nu, d'un gris presque noir, dont la tête se creuse en cuvette sous de fins mâts.",
        "ACA" => "La cité d'acier articulée : des corps tenus par un cou creux ou pincés à la taille, de grandes lames qui se plient, et de longues fentes d'un blanc froid.",
        "ACB" => "La cité d'acier des bastions : des masses arrondies, serrées les unes contre les autres comme des remparts, sous une lumière verte.",
        "ACF" => "La cité d'acier des falaises : des murs aveugles taillés en grands créneaux, des toits pavés, un gris plus chaud et des lumières d'ambre.",
        "ECP" => "Une écuménopole posée sur un seul plancher : on y va à pied d'un bout à l'autre, entre des monolithes de toutes tailles entassés le long de vieilles rues, jusqu'aux gradins où le sol s'ouvre sur le vide.",
        "ECJ" => "Une ville basse et verte, semée de jardins et de bosquets entre les constructions.",
        "ECG" => "Une ville sous le givre : des tours bleutées aux toits enneigés, sur un monde froid.",
        "ECM" => "Pas encore une écuménopolis : des mégalopoles de centaines de millions d'habitants s'étalent le long des côtes et dans les plaines, en béton brut porté sur de hautes lames, entre des champs, des haies et des bois.",
        // Humides — continentaux
        "RET" => "Ses forêts forment de grands réseaux ramifiés, comme les vaisseaux d'une rétine vus d'orbite, séparés par des clairières pâles.",
        "FOR" => "Une forêt presque continue recouvre les continents, des tropiques aux abords des pôles ; peu de prairies, beaucoup de pluie.",
        "LAC" => "Des continents criblés de milliers de lacs, laissés par le retrait d'anciens glaciers ou par un sol imperméable.",
        "TIE" => "Un climat doux et uniforme : peu d'écart entre l'équateur et les pôles, presque pas de calottes, une légère brume.",
        "MYC" => "Les champignons y ont pris la place des plantes : des tapis pâles et laiteux couvrent les terres humides sous un ciel brumeux.",
        "SAK" => "Sa végétation dominante fleurit en rose et en blanc, couvrant les continents de teintes de cerisiers en fleur.",
        "MOU" => "Des collines arrondies tapissées de mousses épaisses, sous un ciel souvent couvert et humide.",
        "MAI" => "Des terres basses à peine au-dessus de la mer, noyées de marais, de chenaux et d'eaux sombres chargées de matière organique.",
        "CRT" => "Sa végétation est riche en carotènes plutôt qu'en chlorophylle : les forêts y sont jaune orangé.",
        "MEG" => "Une flore géante, aux arbres de plusieurs centaines de mètres, entretenue par une atmosphère dense et humide. Une rareté.",
        "PET" => "D'anciennes forêts changées en pierre par les minéraux de l'eau : des étendues de bois pétrifié aux teintes minérales. Une rareté.",
        // Humides — océaniques
        "CAS" => "Des côtes montagneuses battues par les tempêtes océaniques, couvertes de forêts pluviales tempérées et de cascades.",
        "CRA" => "Ses terres sortent de la mer en falaises abruptes et en reliefs déchiquetés : peu de plaines, beaucoup d'à-pic.",
        "MRC" => "Des mers peu profondes et troubles, chargées de vase et de végétation, bordées de marais côtiers sous la brume.",
        "BRM" => "Brouillards et plafonds bas presque permanents : la surface se devine sous un voile humide et des nuages épais.",
        "VAR" => "Ses mers abritent d'immenses forêts de varech qui teintent l'eau de brun et de vert olive.",
        "ALG" => "Des proliférations d'algues roses colorent ses océans, des côtes jusqu'au large.",
        "COL" => "Ses roches volcaniques se sont figées en orgues basaltiques : falaises et plateaux taillés en colonnes.",
        "FLA" => "Des marées puissantes découvrent et recouvrent d'immenses estrans, semés de flaques et de lagunes.",
        "BAR" => "Ses rivages rocheux sont incrustés de colonies d'organismes à coquille, qui donnent aux côtes une teinte calcaire.",
        "REC" => "Des récifs coralliens géants dessinent des lagons turquoise sur des milliers de kilomètres. Une rareté.",
        "ARC" => "Les terres émergées se réduisent à des chapelets d'îles éparpillées sur un océan planétaire. Une rareté.",
        // Humides — tropicaux
        "TAT" => "Des atolls et des lagons sous un climat tropical chaud, régulièrement balayés par des cyclones.",
        "MAN" => "Ses côtes basses et ses deltas sont envahis de mangroves, où la terre et l'eau se mêlent sur des centaines de kilomètres.",
        "TEP" => "Des plateaux tabulaires aux parois verticales, les tepuys, dominent une jungle profonde comme des îles dans le ciel.",
        "CEN" => "Un sous-sol calcaire percé de gouffres remplis d'eau douce, les cénotes, sous une forêt tropicale.",
        "FON" => "Une jungle où les champignons dominent : chapeaux géants et filaments couvrent le sol d'une forêt humide.",
        "AER" => "Une atmosphère épaisse et haute, chargée de nuages : la vie s'y est en partie installée dans les airs.",
        "NEN" => "Des eaux calmes et peu profondes couvertes de plantes flottantes, comme des nénuphars à l'échelle d'une planète.",
        "OBS" => "Une jungle poussée sur d'anciens champs de lave : verre volcanique noir et végétation luxuriante.",
        "ORA" => "Des orages permanents : énormes cellules convectives, cyclones fréquents et pluies diluviennes.",
        "GEO" => "Une activité géothermique intense : geysers, sources chaudes et volcans entretiennent une jungle sous une brume chaude. Une rareté.",
        "BIO" => "Ses océans et sa végétation émettent leur propre lumière : la face nocturne luit faiblement. Une rareté.",
        // Secs — déserts
        "DUN" => "D'immenses mers de sable, les ergs, sculptées par des vents réguliers en croissants, en longues crêtes parallèles et en étoiles, autour de massifs sombres et de plaines de pierre.",
        "OAS" => "Un désert où l'eau affleure par endroits : des sources bleues cerclées de palmeraies et de jardins, entre dunes, steppes à acacias et croûtes de sel.",
        "OUT" => "Des étendues rougeâtres et plates, semées de touffes de spinifex, de termitières et de rochers isolés, avec des lacs de sel et des rivières à sec bordées de gommiers, comme l'arrière-pays australien.",
        "CTE" => "Un désert bordé de mers : des côtes arides où le sable rencontre directement l'océan.",
        "FNG" => "Même dans la sécheresse, des champignons coriaces forment des croûtes colorées sur le sable.",
        "FER" => "Des sables chargés d'oxydes de fer, d'un rouge sombre, sur des déserts entiers.",
        "CAC" => "Un désert vivant, couvert de plantes succulentes et de cactus qui stockent l'eau rare.",
        "POU" => "Des tempêtes de poussière soulèvent en permanence une brume fine qui voile le ciel.",
        "SOD" => "Des affleurements de minéraux bleus, comme la sodalite, colorent ses déserts.",
        "SEL" => "D'anciennes mers évaporées ont laissé d'immenses salines blanches et éblouissantes. Une rareté.",
        "AQU" => "Sous le désert, d'immenses nappes d'eau remontent par endroits en lacs et en vallées verdoyantes. Une rareté.",
        // Secs — arides
        "MES" => "Des tables de grès rouge à sommet plat, en gradins, isolées par l'érosion : bois de genévriers sur leurs têtes, cheminées de fées à leurs pieds, plaines de sable et de sauge entre elles.",
        "DBR" => "Un désert côtier où l'eau n'arrive que par le brouillard : lichens orange et gris-vert sur les graviers, collines vertes face à la mer, dunes et salines pâles derrière, au bord d'une mer froide pleine de plancton.",
        "MED" => "Un climat méditerranéen : pinèdes et chênes verts, maquis en fleurs, garrigues à oliviers et cyprès, collines d'herbe dorée, lavandes, falaises de calcaire, lagunes roses et criques claires sur des herbiers.",
        "PRV" => "Des côtes de calcaire blanc entaillées de calanques : criques émeraude, petites plages au fond des anses, îlots, pins accrochés aux falaises ; derrière, maquis, garrigue, oliviers et crêtes nues. Quelques côtes de roche rouge.",
        "BAD" => "Une haute prairie que l'érosion a dévorée : collines d'argile nue rayées de rouge, de crème et de gris, ravins sans nombre, troncs pétrifiés mis à nu.",
        "SUC" => "Des plantes grasses de toutes les couleurs : forêts de cactus candélabres, tapis de jade et de rouge, plaines entières en fleurs, dômes de granite et salines.",
        "STR" => "D'anciens fonds de mer plissés puis entaillés : des bandes rouges, crème et vertes d'un horizon à l'autre, en marches le long des canyons.",
        "AME" => "Des sables lilas et des roches violettes, traversés de veines de quartz blanc et semés de cratères tapissés de cristaux d'améthyste, sous des arbres prune.",
        "PRI" => "Une planète jeune, à peine refroidie : coulées noires, cônes de scories, geysers et sources chaudes cerclées de microbes orange, premiers voiles verts, mer chargée de fer. Une rareté.",
        "COR" => "Le fond d'une mer disparue : anneaux de récifs roses, bassins de craie, terrasses de corail fossile où des coraux de pierre tiennent encore debout. Une rareté.",
        // Secs — savanes
        "STE" => "La steppe : des plaines d'herbes plumeuses argentées et dorées coupées de petites vallées à peupliers, armoise sur les terres sèches, bosquets ronds là où il pleut, champs de tulipes et lacs salés, bleus ou roses, cerclés de rouge.",
        "PRA" => "Des herbes plus hautes qu'un homme, vertes, dorées ou rousses, à perte de vue : milliers de mares rondes, champs de fleurs grands comme des comtés, vieux chênes isolés, cicatrices noires des feux qui reverdissent.",
        "VEL" => "De hauts plateaux fauves en gradins, comme le veld d'Afrique australe : terre rouge, acacias parasols, amas de granite aux aloès en fleur, termitières, mares à sec et ronds nus au milieu de l'herbe.",
        "SEM" => "Un monde semi-aride : baobabs et acacias sur de maigres pâturages, brousse rangée en bandes, lits de rivières à sec, tables de roche rouille, et des mers réduites qui ont laissé leurs anciens rivages et leur sel.",
        "TRE" => "Des forêts de trembles aux troncs blancs : chaque clone, un seul arbre aux milliers de troncs, prend sa propre couleur, or, citron, vert ou orange. Entre elles, prairies fleuries, étangs sombres et sapins sur les hauteurs.",
        "GRE" => "Un pays de grès rouge et ocre : longues murailles parallèles, tours, arches percées par le vent et cheminées de fées, sables et sauge à leurs pieds, pins et peupliers dans les couloirs où l'eau s'attarde.",
        "TUR" => "Des collines gorgées de cuivre : malachite verte, azurite bleue et chapeaux de rouille ; l'herbe et les arbres en prennent une teinte bleu-vert, et des bassins turquoise se cerclent de blanc.",
        "CLC" => "Une terre blanche de craie et de calcaire : gazon ras, dallages fendus, champs d'aiguilles de pierre, falaises claires, et des sources si limpides qu'elles paraissent sans fond.",
        "MOS" => "Rythmée par la mousson : après les pluies, herbe éclatante, plaines sous l'eau brune, rivières à plusieurs bras et forêts de tecks, de palmiers et de banians ; ailleurs, la savane dorée attend encore, au pied de dômes de granite.",
        "HAR" => "Des herbes comme du métal brossé, où l'on voit passer chaque rafale : plaines d'argent, longs dos d'ardoise sombre, bois au feuillage bleu-gris, linaigrettes et petits lacs noirs.",
        "DOL" => "Des pâturages de calcaire criblés de dolines : puits ronds de toutes tailles, les uns gardant un lac bleu, les autres une forêt engloutie au pied de leurs parois ; terre rouge et dallages entre eux. Une rareté.",
        "SUP" => "Presque toutes les terres en un seul continent : là où la pluie entre, des forêts d'un autre âge, conifères géants, fougères arborescentes et prêles ; puis la savane, puis un cœur trop loin des nuages, grès rouges, dunes et salines. Une rareté.",
        // Froids — arctiques
        "FRI" => "Encore plus froide qu'un monde glaciaire ordinaire : la glace couvre presque tout, jusqu'à l'équateur.",
        "GLC" => "D'immenses glaciers de vallée et des inlandsis aux reliefs acérés.",
        "ANT" => "Un monde antarctique : une calotte continentale épaisse entourée de mers gelées.",
        "EOL" => "Des vents glacés incessants balaient des plaines de glace sèche et polie.",
        "PIC" => "Des cornes de glace bleue et de roche noire se dressent au-dessus des glaciers, entre des champs de lames taillées par le soleil ; près de l'équateur, la mousse et les fleurs gagnent les vallées.",
        "CRV" => "Une calotte qui s'étire et se déchire : crevasses par centaines, bleues jusqu'au fond, rivières et lacs de fonte à sa surface, îlots de mousse là où elle dégèle.",
        "FES" => "Des sources riches en fer suintent de la glace et la tachent de rouille.",
        "LSG" => "L'été, des lacs d'eau de fonte bleu vif se forment à la surface des glaciers.",
        "TEM" => "Des tempêtes polaires d'une violence rare : cyclones et blizzards presque permanents.",
        "ICE" => "Une mer froide semée d'icebergs détachés des calottes polaires. Une rareté.",
        "DUG" => "Des dunes de neige et de glace modelées par le vent sur des plaines gelées.",
        // Froids — toundras
        "TOU" => "Des tourbières gorgées d'eau sur un sol gelé en profondeur, le permafrost.",
        "MYE" => "Sous la neige, d'immenses réseaux de champignons, les mycéliums, colonisent la toundra.",
        "BOU" => "Un dégel partiel transforme la toundra en étendues de boue et de flaques.",
        "BAS" => "Une toundra posée sur des coulées de basalte sombre, à peine couvertes de lichens.",
        "TUY" => "Des volcans ont percé la glace en formant des tuyas, des montagnes à sommet plat.",
        "CRY" => "Des cryovolcans y crachent de l'eau et de l'ammoniac qui regèlent aussitôt en coulées.",
        "LIS" => "La lisière où la forêt boréale cède la place à la toundra : bosquets épars et plaines ouvertes.",
        "TBE" => "D'épaisses couches de tourbe sombre accumulées sur des millénaires dans le froid.",
        "TRA" => "L'eau chaude y bâtit la pierre : terrasses blanches et rouille par milliers, chacune avec son bassin turquoise ou vert, fumerolles, et autour la toundra, ses mélèzes dorés et la neige.",
        "CFL" => "Une flore adaptée au gel, aux teintes bleues, qui pousse à même la glace. Une rareté.",
        "LIC" => "Des lichens orange, jaunes et verts colorent les roches nues de la toundra. Une rareté.",
        // Froids — alpins
        "BOR" => "Des épicéas à perte de vue sur les collines laissées par les glaciers, de longs lacs sombres, des tourbières rousses et des brûlis roses d'épilobes.",
        "NEI" => "La neige presque toute l'année : congères, sapins ensevelis, lacs de glace bleue et crêtes noires ; vers l'équateur, une toundra rouge d'automne.",
        "HTE" => "De hauts plateaux d'herbe paille entaillés de gorges, des collines aux couches peintes, des lacs bleus ou rouges cernés de sel et des séneçons géants.",
        "FDU" => "D'anciennes dunes fixées par les pins, des étangs et de la bruyère dans les creux, et du sable nu partout où le vent a rouvert la forêt.",
        "FJO" => "Des vallées creusées par les glaciers, aux parois à pic, remplies de lacs turquoise ; prairies de lupins et bouleaux en bas, vieilles neiges en haut.",
        "FLO" => "Pendant un court été, les prairies d'altitude se couvrent de fleurs éclatantes.",
        "TAI" => "Une taïga sans fin, forêt de conifères sombres sur sol gelé.",
        "CRN" => "Un craton : un très vieux bouclier continental, usé et marqué d'anciens cratères.",
        "RAV" => "Des montagnes entaillées de ravins et de gorges profondes par les torrents.",
        "GVO" => "Des volcans actifs sous les glaciers provoquent des débâcles et des panaches de vapeur. Une rareté.",
        "LAN" => "Des gisements de terres rares, les lanthanides, colorent ses montagnes de teintes inhabituelles. Une rareté.",
        // Volcaniques
        "ASH" => "Des volcans en éruption continue ont recouvert la planète de cendres grises ; des bouches incandescentes y luisent encore.",
        // Peu communs
        "SHH" => "Un monde superhabitable : plus grand et plus chaud que la Terre, humide, aux terres basses et aux mers peu profondes. Encore plus propice à la vie que la Terre.",
        "SHS" => "Un monde superhabitable sec : climat chaud et stable, mers intérieures, une biosphère riche malgré l'aridité.",
        "SHF" => "Un monde superhabitable froid : sa grande taille et son atmosphère épaisse le gardent tempéré malgré une étoile plus faible.",
        "KAH" => "Un relief karstique sous la pluie : grottes, gouffres et pitons calcaires noyés de végétation.",
        "KAS" => "Un karst sec : plateaux calcaires criblés de gouffres et de canyons, sans eau en surface.",
        "KAF" => "Un karst gelé : calcaire découpé en arêtes et en gouffres, sous la neige et la glace.",
        "VEH" => "Une face toujours au jour, couverte d'océans et de nuages sous l'étoile ; la face nocturne est prise par les glaces.",
        "VES" => "Rotation synchrone et sécheresse : une face brûlée et desséchée, une face nocturne glacée, presque pas d'eau.",
        "VEF" => "Rotation synchrone sur une orbite froide : même la face éclairée reste fraîche, la face nocturne est gelée.",
        // Gaïa
        "GAH" => "Un monde Gaïa : une biosphère si développée qu'elle régule elle-même son climat. Humide et luxuriant d'un pôle à l'autre.",
        "GAS" => "Un monde Gaïa aride : la vie y maintient un équilibre délicat dans un climat sec, autour de mers intérieures.",
        "GAF" => "Un monde Gaïa froid : la biosphère garde la planète habitable malgré le froid.",
        // Inhabitables
        "SER" => "Un effet de serre emballé : couvert nuageux total, chaleur extrême et pression écrasante sous les nuages.",
        "DIA" => "Une planète carbonée sans atmosphère, dont la croûte est faite de graphite et de diamant.",
        "SGL" => "Un océan entier se cache sous une coquille de glace fracturée ; la vie pourrait exister dans l'obscurité, près des sources hydrothermales.",
        "VOL" => "Une planète au volcanisme incessant : coulées, lacs de lave et éruptions sur toute sa surface.",
        "ETH" => "Des mers d'éthane et de méthane liquides sous une épaisse brume orangée, à près de −180 °C.",
        "HYD" => "Des mers d'hydrocarbures sombres sous une atmosphère brumeuse, sur une planète riche en carbone.",
        "FEM" => "Un monde fait surtout de fer : une croûte métallique, rouillée en surface, criblée de cratères.",
        "ACI" => "Des mers d'acide sulfurique concentré sous une brume jaune et corrosive ; les roches y sont blanchies et rongées.",
        "VRE" => "Si chaude que ses roches fondent puis se figent en verre : une croûte d'obsidienne bleu-noir, et peut-être des pluies de silicates portées par des vents de milliers de km/h.",
        "SAL" => "Ses mers se sont évaporées sous une chaleur écrasante, laissant d'immenses déserts de sel éblouissants autour de saumures résiduelles.",
        "SLF" => "Une lune où le soufre fond en mers orangées et brun-rouge ; elles virent au noir en refroidissant.",
        "VAP" => "Un océan au bord de l'ébullition sous une atmosphère étouffante de vapeur d'eau : chaleur moite, brume permanente et nuages bas.",
        "GSE" => "Une surface de glace de gaz carbonique, la « glace sèche », qui se sublime directement en gaz sous le moindre rayon de soleil.",
        "ERR" => "Une planète éjectée de son système, qui dérive dans le noir interstellaire sans étoile : gelée, éclairée seulement par la lueur des étoiles lointaines.",
        "IRR" => "Collée à une étoile éruptive, elle a perdu son atmosphère sous les rayonnements : une surface stérilisée et noircie, baignée d'une lumière rouge.",
        "HGM" => "Si chaude près de son étoile que le mercure y reste liquide : des mers argentées et miroitantes sur un sol métallique sombre.",
        "TPP" => "Une tempête de poussière planétaire voile tout le ciel d'une brume orange pendant des mois, à la façon des grandes tempêtes martiennes.",
        "AMM" => "Des océans d'ammoniac liquide, plus froids que n'importe quelle mer d'eau, sous un ciel violacé. Une biochimie sans eau y est imaginable.",
        "SAN" => "Ses océans, saturés de fer dissous, ont la couleur du sang séché, comme les mers de la Terre primitive avant l'oxygène.",
        "DCH" => "Malaxée par les marées d'une compagne massive, sa croûte se déchire en fissures de lave et en volcans sur toute sa surface.",
        "MET" => "Une naine couverte de glace de méthane, assombrie en brun-rouge profond par les tholins formés sous le rayonnement.",
        // Géantes
        "GFR" => "Une géante gazeuse éloignée de son étoile : froide, aux bandes pâles, couronnée de nuages d'ammoniac.",
        "GCH" => "Une géante gazeuse chauffée par une étoile proche, aux bandes sombres et aux nuages de silicates.",
        "GSN" => "Une géante trop chaude pour former des nuages : on voit directement les couches profondes de son atmosphère.",
        _ => return None,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_catalogue_variant_is_described() {
        let skip = ["STO", "STB", "STA", "STF", "STK", "STM", "GRG", "SGB", "NBL", "NEU", "NBR"];
        for a in planetgen_core::ARCHETYPES.iter() {
            if a.prefix != a.kind && !skip.contains(&a.prefix) {
                assert!(variant_text(a.prefix).is_some(), "no text for {} ({})", a.prefix, a.name);
            }
        }
    }
}
