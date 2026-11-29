from abc import ABC, abstractmethod
from random import randint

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
  def achetable(self,proprio):
    if self._couleur=="Violet":
      return not self._nom in proprio.etablissements.nom
    else:
      return True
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
    for etab in proprio.etablissements:
      if etab.categorie == self._categorie_cible:
        proprio.recevoir(self._montant)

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
    super().__init__("Stade",6,"tdt","Violet",(6))
    self._montant=2
  def activer(self, proprio,joueur_actif,joueurs):
    for joueur in joueurs:
      if joueur!=proprio: #pour pas que le propriétaire ne se donne lui même de l'argent
        paye=joueur.payer(self._montant)
        proprio.recevoir(paye)

class CentreAffaires(etablissement):
  def __init__(self):
    super().__init__("Centre des affaires",8,"tdt","Violet",(6))
  def activer(self, proprio, joueur_actif,joueurs):
    return None

class ChaineTele(etablissement):
  def __init__(self):
    super().__init__("Chaine de télé",7,"tdt","Violet",(6))
  def activer(self, proprio, joueur_actif,joueurs):
    cible = None
    while cible is None:
      nom_saisi=input("A quel joueur voulez vous prendre de l'argent : ")
      for j in joueurs:
        if j.nom==nom_saisi and j!=proprio:
          cible=j
      if cible is None:
        print("Nom invalide")
    paye=cible.payer(5)
    proprio.recevoir(paye)


#création de toutes les cartes
champ_de_ble=Etab_gain('Champ de blé',1,'ble','Bleu',(1),1)
ferme=Etab_gain('Ferme',1,'cochon','Bleu',(2),1)
foret=Etab_gain('Forêt',3,'rouage','Bleu',(5),1)
mine=Etab_gain('Mine',6,'rouage','Bleu',(9),5)
verger=Etab_gain('Verger',3,'ble','Bleu',(10),3)
boulangerie=Etab_gain('Boulangerie',1,'pain','Vert',(2,3),1)
superette=Etab_gain('Superette',2,'pain','Vert',(4),3)
fromagerie=Etab_gain_par_cat('Fromagerie',5,'usine','Vert',(7),3,'cochon')
fabrique_de_meubles=Etab_gain_par_cat('Fabrique de meubles',3,'usine','Vert',(8),3,'rouage')
marche_fruits_et_legumes=Etab_gain_par_cat('Marché de fruits et légumes',2,'fruit','Vert',(11,12),2,'ble')
cafe=Etab_perte_lanceur('Café',2,'cafe','Rouge',(3),1)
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
                        'Café':[cafe for _ in range(6)],
                        'Restaurant':[restaurant for _ in range(6)],
                        'Centre des affaires':[centreAffaire for _ in range(4)],
                        'Chaine de télé':[chaine_tele for _ in range(4)],
                        'Stade':[stade for _ in range(4)],
                        'Fromagerie':[fromagerie for _ in range (6)],
                        'Fabrique de meubles':[fabrique_de_meubles for _ in range (6)],
                        'Marché de fruits et légumes':[marche_fruits_et_legumes for _ in range (6)]}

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
    if not self.assez_carte(nom):
      return self._liste_cartes[nom][0].cout>argent

  def cout_carte(self,nom):
    if not self.assez_carte(nom):
      return self._liste_cartes[nom][0].cout

  def retirer_carte(self,nom):
    return self._liste_cartes[nom].pop()


class joueur:
  def __init__(self,nom):
    self._nom=nom
    self._etablissements=[]
    self._argent=3
    self._monuments={Gare:False,Parc_attraction:False,Centre_commercial:False,Tour_radio:False}
  @property
  def nom(self):
    return self._nom
  @property
  def etablissements(self):
    return self._etablissements

  def recevoir(self,n): #n est arbitraire
    self._argent+=n

  def payer(self,n):    #si on a pas assez d'argent on donne ce qu'il nous reste
      paye = min(n,self._argent)
      self._argent -= paye
      return paye

  def ajouter_etablissement(self,etablissement):
    self._etablissements.append(etablissement)
  def retirer_etablissement(self,etablissement):
    self._etablissements.remove(etablissement)
  def possede_etablissement(self,etablissement):
    return etablissement in self._etablissements

  def acheter_monument(self,nom:str):
    cible=None
    for mon in self._monuments.keys():
        if mon.nom==nom:
            cible=mon
    if cible==None:
        print(f"monument introuvable")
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
    if not plateau.assez_carte(nom):
      print(f"Plus assez de {nom} sur le plateau")
      return False
    if plateau.pas_assez_d_argent(nom,self._argent):
      print(f"Pas assez d'argent")
      return False
    self.payer(plateau.cout_carte(nom))
    plateau.retirer_carte(nom)
    self.ajouter_etablissement(nom)#ça ça marche pas vu que c'est une liste
    return True

  def a_gagne(self)->bool:
      return all(self._monuments.values())

  def a_2_des(self)->bool:
      return self._monuments[Gare]

  def peut_relancer(self)->bool:
      return self._monuments[Tour_radio]

  def relance_si_double(self)->bool:
      return self._monuments[Parc_attraction]

  def gain_augmente(self)->bool:
      return self._monuments[Centre_commercial]

  def ajouter_monument(self,monument):
    if self._monuments[monument]==False:
      self._monuments[monument]=True

from random import randint
class partie:
  def __init__(self,joueurs:list[joueur]):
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
    nb_des = 1
    #Première conditions pour la gare
    if self._joueur_actif.a_2_des() and demander_oui_non("Voulez vous lancer les 2 dés ?"):
      nb_des = 2
      des = [randint(1,6) for i in range(nb_des)]
      print(f"{self._joueur_actif.nom} a obtenu {sum(des)}")

    #Deuxième conditions pour la Tour radio
    if self._joueur_actif.peut_relancer() and demander_oui_non("Voulez vous relancer ?"):
      des = [randint(1,6) for i in range(nb_des)]
      print(f"{self._joueur_actif.nom} a obtenu {sum(des)}")

    #Troisème conditions pour le parc d'attraction
    double = nb_des == 2 and des[0] == des[1] and self._joueur_actif.relance_si_double()
    #double est un booleen
    return sum(des),double


  def resolution_lancer(self):
    n,relance=self.lancer()
    #boucle anti horraire
    for joueur in range(self._joueurs.index(self._joueur_actif)-1,self._joueurs.index(self._joueur_actif)-len(self._joueurs)-1,-1):
      for etab in joueur[joueur].etablissements:
        if etab.couleur=="Rouge" and n in etab.numeros:
          etab.activer(joueur,self._joueur_actif)
    for joueur in self._joueurs:
      for etab in joueur.etablissements:
        if etab.peut_activer(self._joueur_actif,joueur) and n in etab.numeros:
          etab.activer(joueur,self._joueur_actif,self._joueurs)
