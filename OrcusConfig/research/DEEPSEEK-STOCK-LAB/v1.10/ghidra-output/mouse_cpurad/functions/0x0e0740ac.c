
void FUN_0e0740ac(undefined4 param_1,undefined4 param_2)

{
  char cVar1;
  byte *pbVar2;
  byte bVar3;
  byte bVar4;
  char *pcVar5;
  
  pbVar2 = DAT_0e074140;
  pcVar5 = (char *)*DAT_0e074138;
  cVar1 = *pcVar5;
  if (cVar1 == '\x03') {
    cVar1 = pcVar5[4];
    *DAT_0e07413c = 1;
    FUN_0e073fc8(pcVar5[1],(int)cVar1,*DAT_0e074140);
    bVar4 = pcVar5[5];
    bVar3 = pcVar5[6];
  }
  else if (cVar1 == '\x04') {
    *DAT_0e07413c = 1;
    FUN_0e07401c(pcVar5[1],*pbVar2,pcVar5[4],0,param_1);
    bVar4 = pcVar5[4];
    bVar3 = pcVar5[5];
  }
  else {
    if (cVar1 != '\x06') {
      FUN_0e080a08(DAT_0e074144);
      return;
    }
    cVar1 = pcVar5[4];
    *DAT_0e07413c = 1;
    FUN_0e073e48(pcVar5[1],(int)cVar1,*DAT_0e074140,pcVar5[5],*(undefined4 *)(pcVar5 + 0xc),param_2)
    ;
    bVar4 = pcVar5[6];
    bVar3 = pcVar5[7];
  }
  *DAT_0e07413c = 0;
  if ((byte)(*DAT_0e074140 + 1) <= bVar3) {
    bVar4 = *DAT_0e074140 + 1;
  }
  *DAT_0e074140 = bVar4;
  return;
}

