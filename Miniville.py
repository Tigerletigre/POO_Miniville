from abc import ABC, abstractmethod
from random import randint, choice, random

#Fonction utiles pour plusieurs classes
def demander_oui_non(question):
  reponse = input(question + "y/n").strip().lower()
  while reponse not in ["y","n"]:
    reponse = input("reponds par oui avec y ou non avec n : " + question + "y/n").strip().lower()
  return reponse == "y"

class Carte():

  def __init__(self,nom,cout):
    self._nom=nom
    self._cout=cout

  @property
  def nom(self):
    return self._nom
  @property
  def cout(self):
    return self._cout

class monument(Carte):
  def __init__(self,nom,cout):
    super().__init__(nom,cout)

#ajout des monuments
Gare=monument("Gare",4)
Tour_radio=monument("Tour radio",22)
Parc_attraction=monument("Parc d'attractions",16)
Centre_commercial=monument("Centre commercial",10)

class etablissement(Carte,ABC):
  _COULEURS = {'Violet','Rouge','Bleu','Vert'}
  _CATEGORIE = {'rouage','ble','cochon','usine','cafe','tdt','pain','fruit'}
  def __init__(self,nom,cout,categorie,couleur,numeros):
    super().__init__(nom,cout)
    self._categorie=categorie
    self._couleur=couleur
    self._numeros=numeros

  @property
  def categorie(self):
    return self._categorie
  @property
  def couleur(self):
    return self._couleur
  @property
  def numeros(self):
    return self._numeros

  def peut_activer(self, proprio, lanceur):
        match self._couleur:
            case "Bleu":
              return True
            case "Vert":
              return proprio==lanceur
            case "Violet":
              return proprio==lanceur
            case "Rouge":
              return proprio!=lanceur

  @abstractmethod
  def activer(self,proprio,joueur_actif,joueurs):
    pass


class Etab_gain(etablissement):
  def __init__(self,nom,cout,categorie,couleur,numeros,montant):
    super().__init__(nom,cout,categorie,couleur,numeros)
    self._montant=montant

  def activer(self, proprio, joueur_actif,joueurs):
    bonus=0
    if proprio.gain_augmente() and self._categorie in ["pain","cafe"]:
      bonus=1
    proprio.recevoir(self._montant+bonus)

class Etab_gain_par_cat(etablissement):
  def __init__(self,nom,cout,categorie,couleur,numeros,montant,categorie_cible):
    super().__init__(nom,cout,categorie,couleur,numeros)
    self._montant=montant
    self._categorie_cible=categorie_cible

  def activer(self, proprio, joueur_actif,joueurs):
    for etab in proprio.etablissements.values():
      if etab[-1].categorie == self._categorie_cible:
        proprio.recevoir(self._montant*(len(etab) - 1))

class Etab_perte_lanceur(etablissement):
  def __init__(self,nom,cout,categorie,couleur,numeros,montant):
    super().__init__(nom,cout,categorie,couleur,numeros)
    self._montant=montant

  def activer(self,proprio,joueur_actif,joueurs):
    bonus=0
    if proprio.gain_augmente() and self._categorie in ["pain","cafe"]:
      bonus=1
    paye=joueur_actif.payer(self._montant+bonus)
    proprio.recevoir(paye)

class Stade(etablissement):
  def __init__(self):#(nom,cout,categorie,couleur,numeros,montant) pas besoin
    super().__init__("Stade",6,"tdt","Violet",(6,))
    self._montant=2
  def activer(self, proprio,joueur_actif,joueurs):
    for joueur in joueurs:
      if joueur!=proprio: #pour pas que le propriétaire ne se donne lui même de l'argent
        paye=joueur.payer(self._montant)
        proprio.recevoir(paye)

class CentreAffaires(etablissement):
  def __init__(self):
    super().__init__("Centre des affaires",8,"tdt","Violet",(6,))

  #decideur = le joueur qui choisit (humain : input, bot : hasard) 
  def choisir_carte(self,joueur,decideur):
    cible_carte=None
    while cible_carte is None:
      nom=decideur.nom_carte(joueur)
      if nom in joueur.etablissements and joueur.possede_etablissement(nom):
        if joueur.etablissements[nom][-1].categorie!='tdt':
          cible_carte=nom
        else:
          print("impossible d'échanger cette carte")
      else:
        print("Nom invalide")
    return cible_carte

  def activer(self, proprio, joueur_actif,joueurs):

    cible = proprio.choisir_cible(joueurs,"A quel joueur voulez vous prendre une carte ? ")

    print(f"Établissements de {cible.nom} : ")
    for nom,etab in cible.etablissements.items():
      if len(etab)>1:
        print(f"  - {nom} : x{len(etab)-1}")

    cible_carte=self.choisir_carte(cible,proprio)

    print("Vos établissements : ")
    for nom,etab in proprio.etablissements.items():
      if len(etab)>1:
        print(f"  - {nom} : x{len(etab)-1}")

    don_carte=self.choisir_carte(proprio,proprio)

    proprio.echanger(cible,cible_carte,don_carte)
    print(f"{proprio.nom} a pris {cible_carte} à {cible.nom} et lui a donné {don_carte}")

class ChaineTele(etablissement):
  def __init__(self):
    super().__init__("Chaine de télé",7,"tdt","Violet",(6,))
  def activer(self, proprio, joueur_actif,joueurs):
    cible=proprio.choisir_cible(joueurs,"A quel joueur voulez vous prendre de l'argent : ")
    paye=cible.payer(5)
    proprio.recevoir(paye)


#création de toutes les cartes
champ_de_ble=Etab_gain('Champ de blé',1,'ble','Bleu',(1,),1)
ferme=Etab_gain('Ferme',1,'cochon','Bleu',(2,),1)
foret=Etab_gain('Forêt',3,'rouage','Bleu',(5,),1)
mine=Etab_gain('Mine',6,'rouage','Bleu',(9,),5)
verger=Etab_gain('Verger',3,'ble','Bleu',(10,),3)
boulangerie=Etab_gain('Boulangerie',1,'pain','Vert',(2,3),1)
superette=Etab_gain('Superette',2,'pain','Vert',(4,),3)
fromagerie=Etab_gain_par_cat('Fromagerie',5,'usine','Vert',(7,),3,'cochon')
fabrique_de_meubles=Etab_gain_par_cat('Fabrique de meubles',3,'usine','Vert',(8,),3,'rouage')
marche_fruits_et_legumes=Etab_gain_par_cat('Marché de fruits et légumes',2,'fruit','Vert',(11,12),2,'ble')
cafe=Etab_perte_lanceur('Café',2,'cafe','Rouge',(3,),1)
restaurant=Etab_perte_lanceur('Restaurant',3,'cafe','Rouge',(9,10),2)
centreAffaire=CentreAffaires()
stade=Stade()
chaine_tele=ChaineTele()


#je sais pas ce que vous en penser il reste a ajouter toutes les cartes dans le
#plateau et de changer la fonction acheter dans la classe joueur

class plateau:
  def __init__(self):
    self._liste_cartes={"Superette": [superette for _ in range(6)],
                        "Boulangerie": [boulangerie for _ in range(6)],
                        'Champ de blé':[champ_de_ble for _ in range(6)],
                        'Ferme':[ferme for _ in range(6)],
                        'Forêt':[foret for _ in range(6)],
                        'Mine':[mine for _ in range(6)],
                        'Verger':[verger for _ in range(6)],
                        'Fromagerie':[fromagerie for _ in range (6)],
                        'Fabrique de meubles':[fabrique_de_meubles for _ in range (6)],
                        'Marché de fruits et légumes':[marche_fruits_et_legumes for _ in range (6)],
                        'Café':[cafe for _ in range(6)],
                        'Restaurant':[restaurant for _ in range(6)],
                        'Centre des affaires':[centreAffaire for _ in range(4)],
                        'Chaine de télé':[chaine_tele for _ in range(4)],
                        'Stade':[stade for _ in range(4)]}


  @property
  def liste_cartes(self):
    return self._liste_cartes

  def carte_existante(self,nom):
    return nom in self._liste_cartes.keys()

  def assez_carte(self,nom):
    return len(self._liste_cartes[nom])>0

  def carte_restante(self):
    resultat={}
    for nom, cartes in self._liste_cartes.items():
        resultat[nom]=len(cartes)
    return resultat

  def pas_assez_d_argent(self,nom,argent):
    if self.assez_carte(nom):
      return self._liste_cartes[nom][0].cout>argent

  def cout_carte(self,nom):
    if self.assez_carte(nom):
      return self._liste_cartes[nom][0].cout

  def retirer_carte(self,nom):
    return self._liste_cartes[nom].pop()


class joueur:
  def __init__(self,nom):
    self._nom=nom
    #j'ai tout initialisé a 1 psq c'est beaucoup plus simple pour ajouter un établissement mais du coup pour l'affichage etc bah faudra bien mettre len(truc)-1.
    self._etablissements={"Superette": [superette],"Boulangerie": [boulangerie,boulangerie],'Champ de blé':[champ_de_ble,champ_de_ble],'Ferme':[ferme],'Forêt':[foret],'Mine':[mine],
                          'Verger':[verger],'Fromagerie':[fromagerie],'Fabrique de meubles':[fabrique_de_meubles],'Marché de fruits et légumes':[marche_fruits_et_legumes],
                          'Café':[cafe],'Restaurant':[restaurant],'Centre des affaires':[centreAffaire],'Chaine de télé':[chaine_tele],'Stade':[stade]}
    self._argent=3
    self._monuments={Gare:False,Parc_attraction:False,Centre_commercial:False,Tour_radio:False}
  @property
  def nom(self):
    return self._nom
  @property
  def etablissements(self):
    return self._etablissements
  @property
  def monuments(self):
    return self._monuments
  @property
  def argent(self):
    return self._argent

  def recevoir(self,n): #n est arbitraire
    self._argent+=n

  def achetable(self,nom):
    return not (self._etablissements[nom][-1].couleur=="Violet" and len(self._etablissements[nom])>1)

  def payer(self,n):    #si on a pas assez d'argent on donne ce qu'il nous reste
      paye = min(n,self._argent)
      self._argent -= paye
      return paye

  def ajouter_etablissement(self,nom):
    self._etablissements[nom].append(self._etablissements[nom][-1])
  def retirer_etablissement(self,nom):
    self._etablissements[nom].pop()
  def possede_etablissement(self,nom):
    return len(self._etablissements[nom])>1

  def echanger(self,cible,carte_vole,carte_donne):
    cible.retirer_etablissement(carte_vole)
    self.ajouter_etablissement(carte_vole)
    cible.ajouter_etablissement(carte_donne)
    self.retirer_etablissement(carte_donne)


  def ajouter_monument(self,monument):
    if self._monuments[monument]==False:
      self._monuments[monument]=True

  def acheter_monument(self,nom:str):
    cible=None
    for mon in self._monuments.keys():
        if mon.nom==nom:
            cible=mon
    if cible==None:
        print("monument introuvable")
        return False
    if self._monuments[cible]:
        print(f"Vous avez déjà construit '{nom}'.")
        return False
    if self._argent<cible.cout:
        print(f"Pas assez d'argent pour '{nom}'")
        return False
    self.payer(cible.cout)
    self._monuments[cible]=True
    return True

  def acheter_carte(self,nom,plateau):
    if not plateau.carte_existante(nom):
      print(f"La carte {nom} n'existe pas")
      return False
    if not self.achetable(nom):
      print(f"Vous avez déjà construit '{nom}'.")
      return False
    if not plateau.assez_carte(nom):
      print(f"Plus assez de {nom} sur le plateau")
      return False
    if plateau.pas_assez_d_argent(nom,self._argent):
      print("Pas assez d'argent")
      return False
    self.payer(plateau.cout_carte(nom))
    plateau.retirer_carte(nom)
    self.ajouter_etablissement(nom)
    return True

  def a_gagne(self):
      return all(self._monuments.values())

  def a_2_des(self):
      return self._monuments[Gare]

  def peut_relancer(self):
      return self._monuments[Tour_radio]

  def relance_si_double(self):
      return self._monuments[Parc_attraction]

  def gain_augmente(self):
      return self._monuments[Centre_commercial]
  
  #decision d'un joueur
  def oui_non(self,question):
      return demander_oui_non(question)
  
  def choisir_achat(self,plateau):
      return input("Nom de la carte ou du monument à acheter (ou'rien' pour passer):")
  
  def choisir_cible(self,joueurs,question):
      while True:
          nom=input(question)
          for j in joueurs:
              if j.nom==nom and j!=self:
                  return j
          print("Nom invalide")
      
  def nom_carte(self,cible):
      return input("Quelle carte voulez vous prendre ? ")

#joueur qui décide au hasard uniformément mais avec un poid de 0.3 pour ne rien faire du tour
class bot(joueur):
  def oui_non(self,question):
    return choice([True,False])

  def choisir_achat(self,plateau):
    options=[]
    for mon,vf in self._monuments.items():
      if not vf and mon.cout<=self._argent:
        options.append(mon.nom)
    for nom,quantite in plateau.carte_restante().items():
      if quantite>0 and self.achetable(nom) and plateau.cout_carte(nom)<=self._argent:
        options.append(nom)
    if not options or random()<0.3:   #0.3 = probabilité de passer
      return "rien"
    return choice(options)

  def choisir_cible(self,joueurs,question):
    return choice([j for j in joueurs if j!=self])

  def nom_carte(self,cible):
    valides=[nom for nom,etab in cible.etablissements.items()
             if len(etab)>1 and etab[-1].categorie!='tdt']
    return choice(valides)

class partie:
  def __init__(self,noms,bots=()):
    joueurs = [bot(nom) if nom in bots else joueur(nom) for nom in noms if nom is not None]
    self._joueurs=joueurs
    self._tour=0
    self._joueur_actif=joueurs[0]
    self._plateau=plateau()
  @property
  def joueurs(self):
    return self._joueurs
  @property
  def tour(self):
    return self._tour
  @property
  def joueur_actif(self):
    return self._joueur_actif

  def autres_joueurs(self):
    return [joueur for joueur in self._joueurs if joueur!=self._joueur_actif]

  def gagnant(self):
    for joueur in self._joueurs:
      if joueur.a_gagne():
        return joueur
    return None

  def lancer(self)->tuple[int,bool]:
    des=[randint(1,6)]#sinon le return marche pas vu que des est dans gare
    #Première conditions pour la gare
    if self._joueur_actif.a_2_des() and self._joueur_actif.oui_non("Voulez vous lancer les 2 dés ?"):
      des.append(randint(1,6))
      print(f"{self._joueur_actif.nom} a obtenu {des[0]}+{des[1]}={sum(des)}")
    else:
      print(f"{self._joueur_actif.nom} a obtenu {des[0]}")


    #Deuxième conditions pour la Tour radio
    if self._joueur_actif.peut_relancer() and self._joueur_actif.oui_non("Voulez vous relancer ?"):
      des=[randint(1,6)]
      #faut re demander si il veut lancer 2 dés
      if self._joueur_actif.a_2_des() and self._joueur_actif.oui_non("Voulez vous lancer les 2 dés ?"):
        des.append(randint(1,6))
        print(f"{self._joueur_actif.nom} a obtenu {des[0]}+{des[1]}={sum(des)}")
      else:
        print(f"{self._joueur_actif.nom} a obtenu {des[0]}")

      

    #Troisème conditions pour le parc d'attraction
    double=len(des)==2 and des[0] == des[1] and self._joueur_actif.relance_si_double()
    #double est un booleen
    return sum(des),double


  def resolution_lancer(self):
    self.etat()
    n,relance=self.lancer()
    #boucle anti horraire
    idx = self._joueurs.index(self._joueur_actif)
    for i in range(idx-1,idx-len(self._joueurs),-1):
      for etab in self._joueurs[i].etablissements.values():
        for carte in etab[1:]:
          if carte.couleur=="Rouge" and n in carte.numeros:
            carte.activer(self._joueurs[i],self._joueur_actif,self._joueurs)
    for joueur in self._joueurs:
      for etab in joueur.etablissements.values():
        for carte in etab[1:]:
          if carte.couleur in ("Bleu","Vert") and carte.peut_activer(joueur, self._joueur_actif) and n in carte.numeros:
            carte.activer(joueur,self._joueur_actif,self._joueurs)
    for etab in self._joueur_actif.etablissements.values():
      for carte in etab[1:]:
        if carte.couleur=="Violet" and n in carte.numeros:
          carte.activer(self._joueur_actif,self._joueur_actif,self._joueurs)
    return n,relance

  def achat(self,n):
    joueur=self._joueur_actif
    if joueur.argent==0:
      print(f"Vous avez obtenu {n}")
      print("pas assez d'argent")
      return None
    print(f"\033[1;31m\n--- Phase d'achat de {joueur.nom} ---\033[0m")
    print("\033[35mMonuments disponibles :\033[0m")
    for mon,vf in joueur.monuments.items():
      if not vf:
        print(f"  - \033[34m{mon.nom}\033[0m \033[33m({mon.cout} pièces)\033[0m")

    print("\033[35mÉtablissements disponibles :\033[0m")
    for nom,quantite in self._plateau.carte_restante().items():
      if quantite>0:
        cout=self._plateau.cout_carte(nom)
        num=self._plateau.liste_cartes[nom][-1].numeros
        print(f"  - \033[34m{nom}\033[0m \033[32m({cout} pièces, s'active avec {num}, il en reste {quantite})\033[0m")
    print()
    print(f"\033[1;31mVous avez obtenu {n}\033[0m")
    print(f"\033[1;31mVous avez {joueur.argent} pièces \033[0m")
    print()
    while True:
      choix=joueur.choisir_achat(self._plateau)
      if choix=="rien":
        return None
      if choix in [monu.nom for monu in joueur.monuments]:
        if joueur.acheter_monument(choix):
          print(f"{joueur.nom} a acheté {choix}") 
          return None
      else:
        if joueur.acheter_carte(choix, self._plateau):
          print(f"{joueur.nom} a acheté {choix}")
          return None

  def jouer_tour(self):
    relance=True
    while relance:
      n,relance=self.resolution_lancer()
      self.achat(n)
    self._tour+=1
    self._joueur_actif=self._joueurs[self._tour % len(self._joueurs)]

  def etat(self):
    print()
    print(f"Tour {self._tour}")
    print(f"Joueur actif : {self._joueur_actif.nom}")
    print(f"Argent : {self._joueur_actif.argent}")
    print()
    print("Monuments :")
    for mon,vf in self._joueur_actif.monuments.items():
      if vf:
        print(f"  - {mon.nom}")
    print()
    print("Établissements :")
    for nom,etab in self._joueur_actif.etablissements.items():
      if len(etab)>1:
        print(f"  - {nom} : x{len(etab)-1}")
    print()

  def jouer(self):
    while self.gagnant() is None:
      self.jouer_tour()
    print(f"{self.gagnant().nom} a gagné !")


def init():
  while True:
    try:
      n=int(input("Bonjour, à combien voulez vous jouer ? "))
    except ValueError:
      print("Entre un nombre")
      continue
    if 2<=n<=4:
      break
    print("le nombre de joueurs doit être entre 2 et 4")

  noms=[]
  bots=[]
  for i in range (n):
    nom = input(f"Nom du joueur {i+1} : ")
    noms.append(nom)
    if demander_oui_non("Est-ce un bot ? "):
        bots.append(nom)
  p=partie(noms,bots)
  p.jouer()
  
if __name__=="__main__":
  init()




