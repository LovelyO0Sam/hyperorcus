
void FUN_0e07eb30(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e07eb4c + 0xc) = DAT_0e07eb50 | *(uint *)(DAT_0e07eb4c + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

