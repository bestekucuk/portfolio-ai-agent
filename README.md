# portfolio-ai-agent

A prototype for turning free-form repository documentation into portfolio cards.

## İlk deneme
Python 3 ile proje klasöründe `python preview.py` ve ardından `python -m unittest -v` çalıştır.
Örneklerde AI rolü elle verilmiştir. CommerceFlow geliştirme sırasında AI kullanır. Portfolio AI Agent ise proje açıklaması üretmek için AI kullanacak.
AGENT.md modelin okuyacağı kuralları içerir. preview.py bu kurallardaki ai_role alanına göre bölümleri seçer.
Sonraki aşamada Copilot CLI çağrısına AGENT.md içeriği açıkça eklenecek. Henüz ağ bağlantısı, otomatik analiz veya yayınlama yok.
