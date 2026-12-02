#include <bits/stdc++.h>
using namespace std;
struct Project { string id,name; long long cost; vector<int> supporters; };
struct Data { long long B=0; vector<string> voters; vector<Project> P; vector<vector<int>> ballots; };
static vector<string> split(const string&s,char d){vector<string>v; string x; stringstream ss(s); while(getline(ss,x,d))v.push_back(x); return v;}
Data parsePB(string path){
 ifstream f(path); if(!f) throw runtime_error("cannot open "+path);
 string line,section; vector<string> hdr; bool header=false; Data d;
 unordered_map<string,int> projectIndex;
 while(getline(f,line)){
  if(!line.empty()&&line.back()=='\r')line.pop_back();
  if(line.empty())continue;
  auto row=split(line,';');
  string first=row[0]; transform(first.begin(),first.end(),first.begin(),::tolower);
  if(first=="meta"||first=="projects"||first=="votes"){section=first;header=true;continue;}
  if(header){hdr=row;header=false;continue;}
  if(section=="meta"){if(row.size()>1&&row[0]=="budget")d.B=stoll(row[1]);}
  else if(section=="projects"){
   int idcol=0,costcol=-1,namecol=-1;
   for(int i=0;i<(int)hdr.size();i++){string h=hdr[i];transform(h.begin(),h.end(),h.begin(),[](unsigned char c){return tolower(c);});if(h=="project_id")idcol=i;if(h=="cost")costcol=i;if(h=="name")namecol=i;}
   if(idcol<(int)row.size()&&costcol<(int)row.size()){
    Project p; p.id=row[idcol]; p.cost=stoll(row[costcol]); if(namecol>=0&&namecol<(int)row.size())p.name=row[namecol];
    projectIndex[p.id]=d.P.size(); d.P.push_back(move(p));
   }
  } else if(section=="votes"){
   int idcol=0,votecol=-1;
   for(int i=0;i<(int)hdr.size();i++){string h=hdr[i];transform(h.begin(),h.end(),h.begin(),[](unsigned char c){return tolower(c);});if(h=="voter_id"||h=="vote_id")idcol=i;if(h=="vote")votecol=i;}
   if(idcol<(int)row.size()){
    string vid=row[idcol]; int vi=d.voters.size();d.voters.push_back(vid);
    vector<int> ballot;
    if(votecol>=0&&votecol<(int)row.size())for(string pid:split(row[votecol],',')){auto it=projectIndex.find(pid);if(it!=projectIndex.end()){ballot.push_back(it->second);d.P[it->second].supporters.push_back(vi);}}
    d.ballots.push_back(move(ballot));
   }
  }
 }
 return d;
}
long long totalCost(const vector<int>&W,const vector<Project>&P){long long s=0;for(int c:W)s+=P[c].cost;return s;}
vector<int> mesFixed(const Data&d,long long totalBudget){
 int n=d.voters.size(),m=d.P.size(); vector<double>b(n,(double)totalBudget/n);vector<double> rem(m,-1);
 for(int c=0;c<m;c++)if(d.P[c].cost>0&&!d.P[c].supporters.empty())rem[c]=d.P[c].supporters.size();
 vector<int> committee;
 while(true){
  vector<int> order;for(int c=0;c<m;c++)if(rem[c]>=0)order.push_back(c);
  stable_sort(order.begin(),order.end(),[&](int a,int z){return rem[a]>rem[z];});
  int best=-1; double bestEff=0,bestPay=INFINITY;
  for(int c:order){
   if(rem[c]<bestEff)break;
   const auto&ap=d.P[c].supporters;double capacity=0;for(int i:ap)capacity+=b[i];
   if(capacity<d.P[c].cost){rem[c]=-1;continue;}
   vector<double> vals;vals.reserve(ap.size());for(int i:ap)vals.push_back(b[i]);sort(vals.begin(),vals.end());
   double paid=0;int denom=vals.size();
   for(int j=0;j<(int)vals.size();j++){
    double maxPay=(d.P[c].cost-paid)/denom;double eff=d.P[c].cost/maxPay;
    if(maxPay>vals[j]){paid+=vals[j];denom--;}
    else{rem[c]=eff;if(eff>bestEff){bestEff=eff;bestPay=maxPay;best=c;}break;}
   }
  }
  if(best<0)break;
  committee.push_back(best);for(int i:d.P[best].supporters)b[i]-=min(b[i],bestPay);rem[best]=-1;
 }
 return committee;
}
int main(int argc,char**argv){
 if(argc<2){cerr<<"input file required";return 2;}Data d=parsePB(argv[1]);int n=d.voters.size(),m=d.P.size();long long B=d.B;
 if(n<=0||B<=0){cerr<<"invalid empty electorate or budget";return 2;}
 auto mes=mesFixed(d,B);long long current=totalCost(mes,d.P);int rounds=0;long long virtualBudget=B;
 while(true){
  bool exhaustive=true;vector<char> in(m,false);for(int c:mes)in[c]=true;
  for(int c=0;c<m;c++)if(!in[c]&&!d.P[c].supporters.empty()&&current+d.P[c].cost<=B){exhaustive=false;break;}
  if(exhaustive)break;long long newBudget=virtualBudget+n;auto next=mesFixed(d,newBudget);long long nextCost=totalCost(next,d.P);
  if(nextCost<=B){mes=move(next);current=nextCost;virtualBudget=newBudget;rounds++;}else break;
 }
 vector<int> order(m);iota(order.begin(),order.end(),0);
 stable_sort(order.begin(),order.end(),[&](int a,int b){return d.P[a].supporters.size()>d.P[b].supporters.size();});
 vector<char> in(m,false);for(int c:mes)in[c]=true;vector<int> greedy;
 for(int c:order)if(!in[c]&&current+d.P[c].cost<=B){mes.push_back(c);in[c]=true;greedy.push_back(c);current+=d.P[c].cost;}
 int reached=0,edgeSel=0,edges=0,maxLoad=0;
 for(auto&ballot:d.ballots){int load=0;for(int c:ballot){edges++;if(in[c]){edgeSel++;load++;}}if(load)reached++;maxLoad=max(maxLoad,load);}
 cout<<"{\"voters\":"<<n<<",\"projects_total\":"<<m<<",\"budget\":"<<B<<",\"selected_projects\":[";
 for(int i=0;i<(int)mes.size();i++){if(i)cout<<",";cout<<"\""<<d.P[mes[i]].id<<"\"";}
 cout<<"],\"greedy_added\":[";
 for(int i=0;i<(int)greedy.size();i++){if(i)cout<<",";cout<<"\""<<d.P[greedy[i]].id<<"\"";}
 cout<<"],\"add1_rounds\":"<<rounds<<",\"mes_budget_total\":"<<virtualBudget<<",\"total_cost\":"<<current<<",\"budget_left\":"<<B-current<<",\"budget_utilization_pct\":"<<(100.0*current/B)<<",\"voters_reached\":"<<reached<<",\"voter_reach_pct\":"<<(100.0*reached/n)<<",\"approval_edges_selected\":"<<edgeSel<<",\"approval_edges_total\":"<<edges<<",\"approval_edge_coverage_pct\":"<<(edges?100.0*edgeSel/edges:0)<<",\"max_selected_projects_on_one_ballot\":"<<maxLoad<<",\"projects\":[";
 for(int c=0;c<m;c++){if(c)cout<<",";int pos=find(mes.begin(),mes.end(),c)-mes.begin();cout<<"{\"project_id\":\""<<d.P[c].id<<"\",\"project_name\":\"";for(char ch:d.P[c].name){if(ch=='"'||ch=='\\')cout<<'\\';if(ch=='\n'||ch=='\r')continue;cout<<ch;}cout<<"\",\"cost\":"<<d.P[c].cost<<",\"supporters\":"<<d.P[c].supporters.size()<<",\"selected\":"<<(in[c]?"true":"false")<<",\"selection_order\":"<<(pos<(int)mes.size()?pos+1:0)<<"}";}
 cout<<"]}";
}
