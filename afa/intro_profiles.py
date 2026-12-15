"""Original intro storyboards, independent of combat. Fields: motion, motif, guest(s), title, description."""
RAW = '''
whis|float|staff|bills|O anjo e o deus|Whis desce com seu cajado luminoso; Bills aparece atrás, observa e sai enquanto o anjo pousa.
vados|float|staff|-|A assistente do Universo 6|Vados flutua sobre anéis turquesa, ergue o cajado e pousa suavemente.
awamo|float|staff|-|Anjo do Universo 1|Awamo desce suavemente, ergue o cajado e assume a guarda.
sour|float|staff|-|Anjo do Universo 2|Sour desce suavemente, ergue o cajado e assume a guarda.
camparri|float|staff|-|Anjo do Universo 3|Camparri desce suavemente, ergue o cajado e assume a guarda.
cognac|float|staff|-|Anjo do Universo 4|Cognac desce suavemente, ergue o cajado e assume a guarda.
cukatail|float|staff|-|Anjo do Universo 5|Cukatail desce suavemente, ergue o cajado e assume a guarda.
korn|float|staff|-|Anjo do Universo 8|Korn desce suavemente, ergue o cajado e assume a guarda.
mojito|float|staff|-|Anjo do Universo 9|Mojito desce suavemente, ergue o cajado e assume a guarda.
kusu|float|staff|-|Anjo do Universo 10|Kusu desce suavemente, ergue o cajado e assume a guarda.
marcarita|float|staff|-|Anjo do Universo 11|Marcarita desce suavemente, ergue o cajado e assume a guarda.
martinu|float|staff|-|Anjo do Universo 12|Martinu desce suavemente, ergue o cajado e assume a guarda.
bills|escort|purple|whis|O despertar da destruição|Whis acompanha Bills na descida; Bills se espreguiça, Whis se afasta e uma esfera violeta anuncia sua presença.
iwan|escort|purple|awamo|Deus da Destruição|Iwan desce acompanhado de Awamo, que se afasta antes da guarda.
helles|escort|purple|sour|Deus da Destruição|Helles desce acompanhado de Sour, que se afasta antes da guarda.
mosco|escort|purple|camparri|Deus da Destruição|Mosco desce acompanhado de Camparri, que se afasta antes da guarda.
quitela|escort|purple|cognac|Deus da Destruição|Quitela desce acompanhado de Cognac, que se afasta antes da guarda.
arak|escort|purple|cukatail|Deus da Destruição|Arak desce acompanhado de Cukatail, que se afasta antes da guarda.
champa|escort|purple|vados|Deus da Destruição|Champa desce acompanhado de Vados, que se afasta antes da guarda.
liquiir|escort|purple|korn|Deus da Destruição|Liquiir desce acompanhado de Korn, que se afasta antes da guarda.
sidra|escort|purple|mojito|Deus da Destruição|Sidra desce acompanhado de Mojito, que se afasta antes da guarda.
rumoosh|escort|purple|kusu|Deus da Destruição|Rumoosh desce acompanhado de Kusu, que se afasta antes da guarda.
belmod|escort|purple|marcarita|Deus da Destruição|Belmod desce acompanhado de Marcarita, que se afasta antes da guarda.
giin|escort|purple|martinu|Deus da Destruição|Giin desce acompanhado de Martinu, que se afasta antes da guarda.
mui_goku|transform|silver|base_goku|Instinto Superior|Goku base permanece imóvel; partículas prateadas sobem, o clarão revela o Instinto Superior e a aura se estabiliza.
vegetto_blue|potara|blue|base_goku,base_vegeta|Potara: Blue|Goku e Vegeta exibem os brincos luminosos, são atraídos um para o outro e Vegetto surge em azul.
vegetto_ssj|potara|gold|base_goku,base_vegeta|Potara: Super Saiyajin|Os brincos brilham, os dois sprites convergem e Vegetto aparece envolto em luz dourada.
vegetto_base|potara|white|base_goku,base_vegeta|O guerreiro Potara|Goku e Vegeta se aproximam sob a luz dos brincos, fundem-se e Vegetto cruza os braços.
gogeta_ssj4|dance|red|base_goku,base_vegeta|Fusão do GT|Goku e Vegeta executam a dança espelhada, tocam os dedos e a fusão revela Gogeta SSJ4. Representação estilizada usando as bases disponíveis.
gogeta_blue|dance|blue|base_goku,base_vegeta|Dança da fusão: Blue|Os dois fazem a dança em sincronia, unem os dedos, e Gogeta emerge num clarão azul.
gogeta_ssj|dance|gold|base_goku,base_vegeta|Dança da fusão: SSJ|Goku e Vegeta deslizam, inclinam-se e unem os dedos; Gogeta surge com aura dourada.
gogeta_base|dance|white|base_goku,base_vegeta|Metamoru|Os dois executam movimentos espelhados até o toque dos dedos e Gogeta assume a postura de luta.
super_buu|rise|pink|-|Majin|Nuvens rosas se reúnem, Super Buu emerge da névoa e estica os braços antes de encarar o adversário.
kid_buu|bounce|pink|-|Caos Majin|Kid Buu salta duas vezes entre pequenas esferas rosas e cai em uma pose agitada.
ssj3_goku|transform|gold|goku|O terceiro nível|Goku se prepara, a luz dourada e os raios crescem e dão lugar ao cabelo longo do SSJ3.
god_goku|transform|flame|base_goku|O poder divino|Goku base recebe um anel vermelho de luz, flutua e reaparece em Super Saiyajin God.
goku_blue|transform|blue|god_goku|Ki divino azul|Goku God concentra energia; a aura rubra dá lugar à azul, revelando Goku Blue.
goku_black|portal|rose|-|O anel do tempo|Uma fenda violeta se abre, Goku Black atravessa e ergue a mão envolta em energia rosa.
zamasu|float|halo|-|A justiça divina|Zamasu desce de um halo verde e abre as mãos com solenidade.
hit|blink|clock|-|Salto temporal|Marcas de relógio congelam brevemente enquanto Hit aparece em dois rastros e guarda os punhos.
teen_gohan|transform|lightning|base_goku|O legado de Goku|Goku aparece como lembrança translúcida atrás de Gohan; raios dourados cercam Gohan e ele firma os punhos.
mystic_gohan|still|white|-|Potencial liberado|Gohan abre os olhos simbólicos sob uma luz branca crescente e assume sua guarda sem transformação.
gohan_beast|transform|lightning|mystic_gohan|O despertar da fera|Gohan Místico concentra energia e um clarão branco-violeta revela a forma Beast.
final_form_frieza|float|purple|-|O imperador|Freeza desce lentamente, com uma esfera violeta pairando sobre a mão, antes de pousar.
golden_frieza|transform|gold|final_form_frieza|Ascensão dourada|Freeza forma final abre os braços, é envolvido por faíscas douradas e reaparece dourado.
base_goku|warmup|white|-|Sempre pronto|Goku chega com um salto leve, alonga os braços e entra na guarda da Escola da Tartaruga.
goku|transform|gold|base_goku|Super Saiyajin|Goku base fecha os punhos, uma coluna dourada se expande e revela seu visual Super Saiyajin.
base_vegeta|cross|blue|-|Orgulho Saiyajin|Vegeta pousa com os braços cruzados, desfaz a pose e assume sua guarda.
vegeta|transform|gold|base_vegeta|Orgulho dourado|Vegeta base concentra ki com os punhos baixos e surge como Super Saiyajin entre faíscas douradas.
god_vegeta|transform|flame|base_vegeta|A chama divina|Vegeta fecha os braços, uma chama vermelha cresce e revela sua forma God.
vegeta_blue|transform|blue|god_vegeta|A evolução azul|Vegeta God é envolvido por ondas azuis e reaparece em Blue, com postura firme.
orange_piccolo|transform|orange|piccolo|O desejo de Shenlong|Luz alaranjada e círculos de energia envolvem Piccolo, revelando Orange Piccolo.
piccolo|cross|wind|-|O guerreiro namekuseijin|Piccolo desce de braços cruzados e uma rajada de vento acompanha a abertura de sua guarda.
broly|stomp|green|-|O poder lendário|Broly aterrissa pesadamente; pedras se erguem e uma aura verde cresce enquanto ele abre os braços.
naruto_kid|clone|smoke|-|Kage Bunshin|Dois clones de Naruto surgem em fumaça; o original faz um selo e os clones desaparecem.
naruto_one_tail|transform|red|naruto_kid|Chakra da Raposa|Naruto criança se agacha, chakra vermelho se espalha e a forma de uma cauda emerge.
sasuke_kid|dash|lightning|-|O último Uchiha|Sasuke desliza para o campo, ergue uma mão envolvida em raios azuis e retorna à guarda.
shikamaru|kneel|shadow|-|O estrategista|Shikamaru se abaixa como se pensasse; uma sombra se estende no chão e recolhe antes de ele se levantar.
tsunade|stomp|green|-|A Quinta Hokage|Tsunade aperta o punho, bate o pé e pequenas pedras sobem com chakra esverdeado.
sakura|warmup|pink|-|Força de Sakura|Sakura prepara as mãos e fecha os punhos, cercada por pequenas pétalas rosas.
sasuke_cs2|transform|shadow|sasuke_kid|Marca da maldição|Sasuke criança se inclina enquanto marcas escuras avançam; uma silhueta revela a forma CS2.
naruto_sage|meditate|orange|-|Energia natural|Naruto permanece agachado, círculos de energia natural se fecham e ele se ergue no Modo Sábio.
naruto_baryon|transform|red|naruto_adulto|Baryon|Naruto concentra chakra vermelho, um clarão revela a capa e as nove caudas.
naruto_six_paths|float|gold|-|Rikudou|Naruto desce envolto em chakra dourado e as nove esferas acompanham seus movimentos.
naruto_adulto|gesture|spiral|-|Sétimo Hokage|Naruto adulto concentra chakra azul e assume a postura de combate.
naruto|clone|spiral|-|O ninja imprevisível|Naruto aparece entre clones; uma espiral azul de Rasengan se forma e desaparece enquanto os clones somem.
sasuke|draw|lightning|-|O vingador|Sasuke entra com a espada baixa, raios percorrem a lâmina e ele ergue a guarda.
deidara|float|birds|-|Arte explosiva|Silhuetas de pássaros de argila passam em volta de Deidara, que desce e estende a mão.
konan|portal|paper|-|Anjo de papel|Folhas de papel se juntam no ar, revelam Konan e se espalham atrás dela como asas.
shisui|blink|green|-|O teletransporte|Três rastros esverdeados de Shisui aparecem sucessivamente e se fundem na postura final.
orochimaru|rise|snake|-|O Sannin das serpentes|Uma serpente estilizada desliza em espiral no chão; Orochimaru emerge e inclina a cabeça.
sasori|still|threads|-|O mestre das marionetes|Fios de chakra descem de suas mãos, tensionam-se e recolhem conforme Sasori assume sua postura.
kisame|draw|water|-|Samehada|Uma onda passa atrás de Kisame; ele ergue a espada e pequenas gotas se dispersam.
kakuzu|cross|threads|-|Os fios de Kakuzu|Fios escuros saem dos ombros e se retraem enquanto Kakuzu descruza os braços.
hidan|draw|circle|-|O ritual de Jashin|Um símbolo circular estilizado aparece no chão; Hidan ergue sua arma e o símbolo desaparece.
itachi|portal|birds|-|Corvos do genjutsu|Um bando de corvos atravessa o campo e revela Itachi, que levanta a mão sem pressa.
obito|portal|spiral|-|Kamui|Uma espiral escura se abre no ar; Obito se materializa e ela se fecha.
tobi|bounce|spiral|-|O mascarado|Tobi aparece de uma espiral, dá um salto desajeitado e se equilibra na guarda.
tobi_guerra|portal|spiral|-|Guerra Ninja|Tobi surge de uma espiral Kamui com máscara branca e gunbai.
pain|float|rings|-|A dor de um deus|Pain desce com os braços abertos e círculos de pressão expandem ao redor dele.
gaara|rise|sand|-|A areia protetora|Um redemoinho de areia se ergue ao redor da cabaça, revela Gaara e recolhe atrás dele.
madara|cross|flame|-|O lendário Uchiha|Madara entra de braços cruzados; uma onda de fogo percorre o chão atrás dele antes de abrir a guarda.
hashirama|stomp|wood|-|O deus dos shinobi|Hashirama faz um selo e raízes se elevam ao redor de seus pés, recolhendo em seguida.
tobirama|dash|water|-|O Segundo Hokage|Uma onda azul acompanha a chegada veloz de Tobirama, que faz um selo e se firma.
hiruzen|draw|smoke|-|O Professor|Hiruzen surge em fumaça, ergue a arma/cajado da sua pose e assume sua posição.
minato|blink|kunai|-|O Relâmpago Amarelo|Uma kunai luminosa aparece, Minato se materializa junto dela em um clarão amarelo e ela some.
kakashi|gesture|lightning|-|O ninja copiador|Kakashi leva a mão à testa como se ajustasse a bandana; um raio azul aparece e desaparece.
neji|meditate|rings|-|O Punho Suave|Um círculo de chakra se desenha no chão enquanto Neji abre as palmas e entra na guarda.
hinata|gesture|blue|-|A determinação Hyūga|Hinata junta as mãos, dois brilhos azuis aparecem nas palmas e ela assume a postura.
jiraiya|stomp|smoke|-|O Sannin dos sapos|Jiraiya chega entre nuvens de invocação e abre os braços em uma pose teatral.
rock_lee|warmup|wind|-|O trabalho duro|Lee faz um aquecimento rápido, com arcos de vento nos braços, e entra na guarda de taijutsu.
might_guy|gesture|green|rock_lee|O poder da juventude|Lee aparece ao lado de Guy; ambos fazem uma pose de incentivo, Lee sai e Guy ergue o punho.
sanji|gesture|flame|-|O cozinheiro de perna negra|Sanji ajeita o traje com a mão, uma pequena chama percorre a perna e se apaga.
whitebeard|stomp|crack|-|O homem mais forte|Barba Branca firma a arma, pisa no chão e linhas de pressão se espalham em volta.
luffy_gear5|transform|cloud|luffy|O despertar de Nika|Luffy se prepara, nuvens brancas giram e revelam Gear 5, que dá um salto alegre.
luffy_gear4|transform|steam|luffy|Boundman|Luffy concentra energia; vapor e ondas de pressão escondem a transformação para Boundman.
luffy_snakeman|transform|steam|luffy|Snakeman|Luffy ergue os braços; vapor em espirais revela Snakeman, que entra numa postura mais veloz.
luffy|gesture|wind|-|O chapéu de palha|Luffy leva a mão à cabeça em alusão ao chapéu, gira os ombros e se prepara.
zoro|draw|green|-|Santoryu|Zoro prepara suas espadas em sequência; três rastros verdes acompanham a pose final.
ichigo|draw|slash|-|O substituto de Shinigami|Ichigo ergue Zangetsu e uma faixa de energia escura e azul passa atrás dele.
uryu|gesture|bow|-|O arqueiro Quincy|Uryū estende a mão, um arco de reishi se desenha no ar e se dissolve.
ichigo_tybw|draw|dual|-|A verdadeira Zangetsu|Ichigo ergue suas lâminas; dois rastros luminosos cruzados destacam a sua postura.
rukia|draw|ice|-|Sode no Shirayuki|Cristais de gelo se formam ao redor de Rukia enquanto ela ergue a espada e flocos se espalham.
ulquiorra|float|green|-|O quarto Espada|Ulquiorra desce lentamente, com um pequeno brilho verde entre as mãos e a aura escura se dispersando.
aizen|gesture|mirror|-|Kyōka Suigetsu|Uma imagem refletida de Aizen desliza lateralmente e desaparece quando ele ergue a mão.
aizen_tybw|rise|purple|-|A pressão espiritual|Aizen se revela a partir de uma silhueta escura e anéis violetas se expandem ao seu redor.
grimmjow|dash|claw|-|O sexto Espada|Grimmjow chega em uma investida felina; três rastros azuis cruzam o ar e desaparecem.
urahara|gesture|rose|-|Benihime|Urahara inclina o chapéu, levanta a bengala e um arco carmesim se abre ao seu lado.
hitsugaya|draw|ice|-|Hyorinmaru|Desembainha Hyorinmaru com neve e cristais.
yamamoto|still|flame|-|Ryujin Jakka|Yamamoto permanece firme com a espada baixa e uma chama junto da ponta; brasas se elevam enquanto a chama pulsa.
zaraki|gesture|gold|-|Kenpachi|Yachiru salta e fica ao lado de Zaraki; ele abre a mão livre, ergue a espada e retorna à postura de ombro.
renji|bankai|red|-|Sōō Zabimaru|Renji normal ergue Zabimaru; uma coluna vermelha revela o braço e a lâmina da Bankai, então ele assume sua guarda.
yhwach|rise|eyes|-|The Almighty|Olhos brancos surgem na escuridão, revelando o manto do Yhwach; a sombra se retrai e os olhos permanecem no sprite.
orihime|gesture|shield|-|Shun Shun Rikka|Seis pequenas luzes douradas giram em torno de Orihime e formam um escudo triangular que depois se dissolve.
yoruichi|blink|lightning|-|Deusa do Shunpo|Rastros rápidos violetas atravessam o campo; Yoruichi surge com relâmpagos amarelos e entra na guarda.
byakuya|draw|petals|-|Senbonzakura|Byakuya ergue a espada e pétalas rosas se espalham ao seu redor, formando uma cortina que se dispersa.
sukuna|transform|red|yuji|O Rei das Maldições|Yuji abaixa a cabeça; um clarão carmesim dá lugar ao sprite de Sukuna, que ergue a mão.
yuji|warmup|red|-|Energia amaldiçoada|Yuji aquece os punhos e duas pequenas ondas de energia carmesim acompanham sua guarda.
gojo|gesture|blue|-|O Ilimitado|Gojo leva a mão aos olhos em referência à venda; anéis azuis se expandem e param diante dele.
megumi|gesture|shadow|-|Dez Sombras|Megumi junta as mãos, uma sombra no chão assume a silhueta estilizada de um cão divino e retorna.
gon|warmup|green|-|Jajanken|Gon fecha o punho, uma esfera verde-amarela se forma na mão e some ao assumir a guarda.
killua|blink|lightning|-|Godspeed|Killua aparece entre rastros brancos e azuis; raios rápidos se dissipam enquanto ele se posiciona.
jolyne|gesture|threads|-|Stone Free|Jolyne estende a mão, fios azuis desenham laços no ar e recolhem enquanto seu Stand aparece pelo renderizador.
gappy|gesture|bubbles|-|Soft & Wet|Bolhas azuis sobem e estouram suavemente enquanto Gappy assume uma pose e seu Stand aparece.
johnny|kneel|stars|-|Tusk|Johnny permanece baixo, uma espiral dourada e estrelas aparecem junto às mãos, e Tusk acompanha a pose quando suportado pelo sprite.
diavolo|blink|clock|-|King Crimson|Um relógio se fragmenta em marcas vermelhas, Diavolo muda de posição em um salto visual e assume sua pose.
kira|gesture|bubbles|-|Killer Queen|Kira ergue uma mão em uma pose tranquila; bolhas lilases aparecem e desaparecem em pequenos clarões.
joseph|warmup|lightning|-|Hamon|Joseph aquece os braços com raios dourados e faz uma pose confiante.
valentine|portal|flag|-|D4C|Uma cortina estilizada com listras se abre; uma imagem duplicada de Valentine cruza a primeira e desaparece.
jonathan|cross|gold|-|O primeiro Joestar|Jonathan firma os pés, ergue os punhos e uma onda dourada de Hamon percorre seu corpo.
giorno|gesture|flowers|-|Gold Experience|Pequenas flores douradas brotam visualmente no chão enquanto Giorno ergue a mão.
josuke|gesture|pink|-|Crazy Diamond|Josuke ajeita o cabelo com a mão, anéis rosa aparecem e o Stand acompanha a pose.
jotaro|gesture|stars|-|Star Platinum|Jotaro leva a mão ao boné, estende o braço e revela Star Platinum por trás dele.
dio|float|clock|-|The World|DIO desce com os braços abertos enquanto um relógio dourado para e The World aparece atrás dele.
polnareff|draw|silver|-|Silver Chariot|Polnareff ergue o braço e rastros prateados destacam a chegada de Silver Chariot.
pucci|gesture|discs|-|Whitesnake|Discos brancos giram em volta de Pucci e se dissolvem quando ele assume a pose.
pucci_lua_nova|transform|clock|pucci|Made in Heaven|Pucci surge entre círculos de relógio acelerados; a luz revela o sprite da forma Lua Nova do jogo.
deku|warmup|lightning|-|One For All|Deku prepara os braços, faíscas verdes percorrem o corpo e ele assume a guarda.
todoroki|gesture|half|-|Meio-frio, meio-quente|Cristais de gelo surgem de um lado e chamas do outro, enquanto Todoroki abre as mãos.
saitama|still|wind|-|Só um herói|Saitama caminha sem pressa, a capa balança com uma brisa e ele permanece impassível.
adam|gesture|stars|-|Olhos do Senhor|Adão ergue a mão e duas pequenas estrelas douradas simbolizam o despertar de seus olhos.
baki|warmup|red|-|O filho do ogro|Baki faz um breve aquecimento de ombros e punhos; uma silhueta vermelha pulsa atrás dele.
zenitsu|kneel|lightning|-|Respiração do Trovão|Zenitsu baixa a cabeça e se prepara; um raio amarelo percorre o chão e ele se ergue na guarda.
tanjiro|draw|water|-|Respiração da Água|Tanjiro ergue a espada e uma onda de água em arco passa ao redor dele.
nezuko|rise|pink|-|A chama rosa|Nezuko emerge de uma sombra baixa e pequenas chamas rosas acompanham seu salto para a postura final.
inosuke|stomp|dual|-|Respiração da Fera|Inosuke aterrissa, abre os braços com as duas espadas e dois rastros cruzados surgem.
tomioka|draw|water|-|Calmaria|Tomioka ergue a lâmina em silêncio; círculos de água se expandem e voltam à superfície calma.
muzan|still|shadow|-|O progenitor|Muzan aparece de uma cortina de sombras, ajeita a postura e linhas escuras se recolhem.
gyutaro|rise|claw|-|As foices carmesins|Gyutaro emerge agachado, abre os braços e dois rastros carmesins se cruzam atrás dele.
kaigaku|draw|darkbolt|-|Trovão negro|Kaigaku ergue a espada sob relâmpagos negros contornados de azul e os dissipa.
gyokko|rise|bubbles|-|O vaso de Gyokko|Um vaso estilizado surge com bolhas; Gyokko emerge acima e a base se dissolve.
hantengu|kneel|shadow|-|A sombra do medo|Hantengu se encolhe; silhuetas sombrias se multiplicam e somem quando ele se prepara.
akaza|stomp|compass|-|Agulha da bússola|Akaza pisa no chão, um floco geométrico azul se desenha aos pés e ele abre a guarda.
douma|gesture|ice|-|Lótus de gelo|Douma ergue os braços, cristais se organizam como uma flor de gelo e se espalham.
kokushibo|draw|moon|-|Respiração da Lua|Kokushibo levanta a espada, crescentes violetas orbitam e desaparecem.
yoriichi|draw|flame|-|Respiração do Sol|Yoriichi eleva a espada, um arco de fogo alaranjado aparece e se apaga lentamente.
obanai|gesture|snake|-|Kaburamaru|Uma serpente branca estilizada desliza junto ao ombro de Obanai enquanto ele ergue a lâmina.
sanemi|draw|wind|-|Respiração do Vento|Sanemi desembainha a espada e arcos de vento verdes giram ao redor da pose.
gyomei|meditate|rings|-|Respiração da Pedra|Gyomei junta as mãos em oração; círculos dourados e fragmentos de pedra surgem junto aos pés.
mitsuri|draw|petals|-|Respiração do Amor|Mitsuri ergue a espada flexível e um arco de pétalas rosas se curva ao redor dela.
tokito|portal|mist|-|Respiração da Névoa|Uma névoa azul cobre o campo e se abre lentamente para revelar Muichiro.
uzui|draw|stars|-|Respiração do Som|Tengen ergue os braços, estrelas e ondas douradas de ritmo se espalham pela tela.
shinobu|float|butterflies|-|Dança da Borboleta|Borboletas lilases acompanham a descida de Shinobu, que pousa com a espada preparada.
rengoku|draw|flame|-|Respiração das Chamas|Rengoku ergue a espada, uma chama dourada e vermelha desenha um arco e se dissipa.
ippo|warmup|wind|-|O boxeador|Ippo entra com pequenos saltos, faz esquivas laterais e fecha a guarda de boxe.
mayuri|gesture|bubbles|-|Mayuri|Mayuri ergue a mão enquanto partículas de energia surgem ao seu redor.
mayuri_hat|gesture|bubbles|-|Mayuri|Mayuri ergue a mão enquanto partículas de energia surgem ao seu redor.
mayuri_horns|gesture|bubbles|-|Mayuri|Mayuri ergue a mão enquanto partículas de energia surgem ao seu redor.
mayuri_hood|gesture|bubbles|-|Mayuri|Mayuri ergue a mão enquanto partículas de energia surgem ao seu redor.
mayuri_golden|gesture|bubbles|-|Mayuri|Mayuri ergue a mão enquanto partículas de energia surgem ao seu redor.
mayuri_masked|gesture|bubbles|-|Mayuri|Mayuri ergue a mão enquanto partículas de energia surgem ao seu redor.
ban|gesture|red|-|Ban|Ban ergue a mão e energia escarlate se dissipa.
light_yagami|gesture|shadow|-|Kira|Light abre o caderno enquanto Ryuk flutua atrás.
escanor|still|gold|-|Sunshine|Escanor entra na forma fraca, cresce sob um clarão solar e ergue Rhitta.
meliodas|draw|gold|-|Lostvayne|Meliodas desembainha Lostvayne e assume a guarda.
meliodas_assault|float|purple|-|Modo Assalto|As asas de sombra se abrem enquanto Meliodas pousa.
eren|still|gold|-|Eren|Eren entra com o casaco escuro, levanta a mão e assume a guarda sob faíscas douradas.
'''
PROFILES={}
for line in RAW.strip().splitlines():
    cid,motion,motif,guests,title,description=line.split('|')
    PROFILES[cid]=(motion,motif,tuple(guests.split(',')) if guests!='-' else (),title,description)

PROFILES['hinata_shoyo']=('warmup','white',(), 'Karasuno','Hinata prepara a recepção e salta para a cortada.')
PROFILES['subaru']=('gesture','purple',(), 'Subaru','Subaru assume sua guarda.')

PROFILES['david_martinez']=('dash','green',(),'Sandevistan','David avança rapidamente e assume a guarda.')

PROFILES['kaneki']=('gesture','red',(),'Kagune','Kaneki ergue a mão, quatro fitas escarlates se abrem e recolhem antes da guarda.')

PROFILES['bakugo']=('gesture','flame',(),'Explosion','Bakugo ergue a manopla, solta faíscas e assume a guarda.')

PROFILES['all_might']=('gesture','gold',(),'Símbolo da Paz','All Might aterrissa, ergue os braços e assume a guarda.')

PROFILES['dabi']=('gesture','spiral',(),'Chamas azuis','Dabi ergue a palma e assume a guarda.')

PROFILES['kirishima']=('gesture','spiral',(),'Red Riot','Kirishima fecha os punhos, endurece e assume a guarda.')

PROFILES['mirio']=('gesture','spiral',(),'Lemillion','Mirio ergue os punhos e assume a guarda, com a capa em movimento.')

PROFILES['endeavor']=('gesture','spiral',(),'Hellflame','Endeavor descruza os braços e acende as chamas.')

PROFILES['shigaraki']=('gesture','spiral',(),'Decay','Shigaraki ergue a mão e assume sua postura.')
PROFILES['uraraka']=('gesture','spiral',(),'Zero Gravity','Uraraka junta as mãos e assume a guarda.')

PROFILES['tokoyami']=('gesture','spiral',(),'Dark Shadow','Tokoyami ergue a mão e invoca Dark Shadow.')

PROFILES['chad']=('gesture','spiral',(),'Gigante','Chad ergue o braço blindado e concentra energia espiritual.')

PROFILES['sukuna_shinjuku']=('gesture','spiral',(),'Rei das Maldições','Sukuna reúne energia carmesim antes do combate.')

PROFILES['jogo']=('gesture','flame',(),'Erupção','Jogo surge entre chamas vulcânicas.')

PROFILES['kizaru']=('gesture','light',(),'Almirante da Luz','Kizaru aparece em um clarão dourado.')

PROFILES['nikola_tesla']=('gesture','electric',(),'Super Automaton β','Tesla ativa o gerador de plasma.')

PROFILES['gol_d_roger']=('gesture','red',(),'Rei dos Piratas','Roger ergue Ace e libera seu Haki.')

PROFILES['shanks']=('gesture','red',(),'Ruivo','Shanks ergue Gryphon e libera seu Haki.')

PROFILES['matsumoto']=('gesture','white',(),'Haineko','Rangiku libera Haineko.')

PROFILES['power']=('gesture','red',(),'Power','Power chega à arena.')

PROFILES['zeus']=('gesture','purple',(),'Pai dos Deuses','Zeus ergue os punhos enquanto uma descarga violeta ilumina a arena.')

for _skin in ("luffy_onigashima", "luffy_dressrosa", "luffy_wano"):
    PROFILES[_skin] = PROFILES["luffy"]
