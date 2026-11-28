# 🚀 Space Dog

Shooter espacial 2D em Pygame, desenvolvido como projeto extensionista.
Você controla o Snoopy numa nave, enfrenta vacas alienígenas, desvia de planetas
indestrutíveis e encara o BOSS **General AUAU**.

![Gameplay](docs/gameplay.gif)

## ✨ Destaques

- 5 níveis com dificuldade crescente e luta final contra um BOSS
- Pixel art autoral, com planetas e inimigos desenhados à mão pela equipe
- 3 tipos de inimigos com comportamentos diferentes
- Fundo com efeito parallax e estrelas pulsantes
- Arquitetura orientada a objetos, dividida em módulos

## 🎮 Como jogar

| Tecla | Ação |
|-------|------|
| A / D ou ← / → | Mover a nave |
| Espaço | Atirar |
| R | Reiniciar |

**Objetivo:** abata a quantidade de inimigos de cada nível, desvie dos planetas
(encostar neles é game over) e derrote o chefe no nível 5.

## ▶️ Como executar

Requisitos: Python 3.10 ou superior (recomendado 3.12 ou 3.13).

```bash
git clone https://github.com/[anabrunats]/space-dogs.git
cd space-dogs
pip install -r requirements.txt
python main.py
```

## 🗺️ Níveis

| Nível | Nome | Meta |
|-------|------|------|
| 1 | Fronteira Desconhecida | 10 abates |
| 2 | Nebulosa | 15 abates |
| 3 | Corredor do Espaço Profundo | 20 abates |
| 4 | Vórtice Hiperespacial | 25 abates |
| 5 | General AUAU (Boss) | Derrotar o chefe |

## 👾 Inimigos

- **Vaca roxa:** desce balançando; cai com um tiro.
- **Vaca-nave (disco):** patrulha o topo da tela e atira; precisa de 3 tiros.
- **Planetas:** indestrutíveis, o tiro ricocheteia; só dá para desviar.
- **General AUAU:** chefe com 60 de vida e rajada tripla.

## 🧱 Estrutura do código

| Arquivo | Responsabilidade |
|---------|------------------|
| `main.py` | Ponto de entrada |
| `jogo.py` | Classe `Jogo`: loop principal, eventos, colisões e HUD |
| `config.py` | Constantes: resolução, cores, balanceamento e níveis |
| `nave.py` | `Nave`: jogador |
| `inimigos.py` | `Inimigo`, `VacaNave` e `Boss` |
| `meteoros.py` | `Meteoro` (planetas) e `Faisca` |
| `projeteis.py` | `Projetil` e `TiroInimigo` |
| `cenario.py` | `Estrelas` (parallax) e `AlienDeco` (menu) |
| `desenho.py` | Funções auxiliares de desenho e sprites |

**Conceitos aplicados:** programação orientada a objetos, herança de
`pygame.sprite.Sprite`, colisão por máscara de pixels, máquina de estados
(menu, jogando, transição, game over, vitória) e cache de rotação para desempenho.

## 👥 Equipe

- Ana Bruna Trajano Sousa
- Samuel Borba Madeiro
- Maria Gabriela Guerra

## 🙏 Créditos

- Biblioteca: [Pygame](https://www.pygame.org)

## 📄 Licença

Código sob licença MIT. Veja o arquivo [LICENSE](LICENSE).
