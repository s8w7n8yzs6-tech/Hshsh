import json
S=lambda say,cap=None,sp=1.15,p=.16:dict(say=say.replace("Thiago","Tchiago"),cap=cap or say,sp=sp,p=p)
V=[
[S("E se todo domingo, no almoço, a sua sogra te perguntasse a mesma coisa:",p=.22),S("e esse tal de trêidi, já deu dinheiro?","e esse tal de trade, já deu dinheiro?",1.08)],
[S("Você começou com mil reais do seu bolso.",p=.1),S("Estudou, respeitou o stop e fez cinco por cento no mês.",p=.18),S("Cinco por cento!",sp=1.02,p=.35),S("Dá cinquenta reais.",p=.2),S("Mal paga a pizza.",sp=1.08)],
[S("Aí você faz o certo: não saca e deixa render.",p=.12),S("Passa o Carnaval, passa o seu aniversário, passa o Natal.",sp=1.2,p=.12),S("Um ano inteiro ganhando todo mês.",p=.35),S("Lucro total: quase oitocentos reais.",sp=1.08)],
[S("Você finalmente faz o saque, compra um tênis, e a conta volta pro começo.",p=.35),S("No domingo, a sogra nem pergunta mais.",sp=1.1)],
[S("Do outro lado da mesa tá o Thiago.",p=.14),S("Começou no mesmo dia que você.",p=.3),S("E o celular dele não para de apitar.",sp=1.1)],
[S("Você cola nele pra descobrir o segredo.",p=.14),S("E descobre o pior: a entrada é a mesma, o stop é o mesmo.",p=.45),S("O dinheiro é que não é dele.",sp=1.05)],
[S("O Thiago opera em mesa proprietária.",p=.14),S("Ele paga uma taxa, faz uma prova e, se passar respeitando as regras,",p=.05),S("opera o capital da mesa e fica com uma parte do lucro.")],
[S("E ele não começou grande.",p=.18),S("Foi uma conta só, mão levinha, morrendo de medo de bater o limite de perda.",sp=1.1)],
[S("Aí veio o primeiro saque.",p=.16),S("Em vez de gastar, ele comprou mais contas.",p=.18),S("Uma ele quebrou, pagou a taxa de novo e seguiu.",p=.14),S("Veio outro saque, e mais contas.")],
[S("Uma virou três.",sp=1.2,p=.14),S("Três viraram oito.",sp=1.2,p=.14),S("Oito viraram vinte.",sp=1.2,p=.25),S("E a mesma operação, no mesmo clique, agora vale em todas elas.",sp=1.25)],
[S("É aí que você entende: o que te travava não era a estratégia.",sp=1.12,p=.55),S("Era o tamanho da conta.",sp=1.0)],
[S("No outro domingo, a sogra chega com a pergunta de sempre.",p=.14),S("Só que agora é pro Thiago:",p=.25),S("meu filho, onde é que faz essa prova?",sp=1.08)],
[S("Ah, e o Thiago sou eu.",sp=1.08,p=.25),S("Quer entender como funciona esse ciclo?",p=.16),S("Toca no botão e me chama no uótsápi.","Toca no botão e me chama no WhatsApp.",1.1)],
[S("E eu opero ao vivo todos os dias.",p=.25),S("Pra saber mais, é só clicar no link da bio.",p=.3),S("E aproveita: já me segue!")],
]
json.dump(V,open('script.json','w'),ensure_ascii=False)
